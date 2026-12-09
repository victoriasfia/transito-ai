import re

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.legal_provision import LegalProvision
from app.rag.embedder import LegalEmbedder, get_embedder
from app.rag.vector_store import FaissVectorStore, get_vector_store
from app.schemas.search import ProvisionSearchItem

EXPLICIT_ARTICLE_RE = re.compile(
    r"\bart(?:igo|\.)?\s*(\d+(?:-[A-Za-z])?)\b", re.IGNORECASE
)


def _to_search_item(prov: LegalProvision, score: float) -> ProvisionSearchItem:
    return ProvisionSearchItem(
        provision_uid=prov.provision_uid,
        article_number=prov.article_number,
        article_heading=prov.article_heading,
        chapter=prov.chapter,
        section=prov.section,
        category=prov.category,
        validity_status=prov.validity_status,
        text_current=prov.text_current,
        amending_laws=prov.amending_laws or [],
        has_revoked_history=bool(prov.revoked_versions),
        source_url=prov.source_url,
        similarity_score=round(score, 4),
    )


async def retrieve_provisions(
    db: AsyncSession,
    query: str,
    top_k: int = 5,
    only_active: bool = True,
    article: str | None = None,
    category: str | None = None,
    chapter: str | None = None,
    embedder: LegalEmbedder | None = None,
    vector_store: FaissVectorStore | None = None,
) -> list[ProvisionSearchItem]:
    """
    Recuperação híbrida:
    1. Detecta menções explícitas de artigos (ex: 'Art. 218', 'artigo 165-A') com match exato SQL.
    2. Executa busca semântica vetorial no FAISS filtrando vigência temporal e metadados no PostgreSQL.
    3. Utiliza fallback lexical caso o índice vetorial ainda não esteja carregado.
    """
    cleaned_query = query.strip()
    if not cleaned_query and not article:
        return []

    results_by_uid: dict[str, ProvisionSearchItem] = {}

    # 1. Busca exata por número de artigo explícito
    target_articles: list[str] = []
    if article:
        norm_art = re.sub(r"^art(?:igo|\.)?\s*", "", article.strip(), flags=re.IGNORECASE)
        norm_art = norm_art.replace("º", "").replace("°", "").strip().upper()
        if norm_art:
            target_articles.append(norm_art)

    for match in EXPLICIT_ARTICLE_RE.finditer(cleaned_query):
        art_num = match.group(1).upper()
        if art_num not in target_articles:
            target_articles.append(art_num)

    if target_articles:
        stmt = select(LegalProvision).where(
            LegalProvision.article_number.in_(target_articles)
        )
        if only_active:
            stmt = stmt.where(LegalProvision.validity_status == "vigente")
        rows = (await db.execute(stmt)).scalars().all()
        for prov in rows:
            results_by_uid[prov.provision_uid] = _to_search_item(prov, 1.0)

    # 2. Busca vetorial semântica no FAISS
    store = vector_store or get_vector_store()
    if cleaned_query and store.load_if_exists():
        emb = embedder or get_embedder()
        q_vec = emb.encode_query(cleaned_query)
        candidates = store.search(q_vec, top_k=max(top_k * 4, 20))

        if candidates:
            score_map = dict(candidates)
            candidate_uids = [uid for uid, _ in candidates]

            stmt = select(LegalProvision).where(
                LegalProvision.provision_uid.in_(candidate_uids)
            )
            if only_active:
                stmt = stmt.where(LegalProvision.validity_status == "vigente")
            if category:
                stmt = stmt.where(LegalProvision.category.ilike(f"%{category}%"))
            if chapter:
                stmt = stmt.where(LegalProvision.chapter.ilike(f"%{chapter}%"))

            provisions = (await db.execute(stmt)).scalars().all()
            for prov in provisions:
                if prov.provision_uid not in results_by_uid:
                    results_by_uid[prov.provision_uid] = _to_search_item(
                        prov, score_map.get(prov.provision_uid, 0.0)
                    )

    # 3. Fallback lexical caso FAISS esteja vazio ou com poucos resultados filtrados
    if cleaned_query and len(results_by_uid) < top_k:
        tokens = [
            tok for tok in re.split(r"\W+", cleaned_query) if len(tok) >= 4
        ][:4]
        if tokens:
            conditions = [
                LegalProvision.text_current.ilike(f"%{tok}%") for tok in tokens
            ]
            stmt = select(LegalProvision).where(or_(*conditions)).limit(top_k)
            if only_active:
                stmt = stmt.where(LegalProvision.validity_status == "vigente")
            if category:
                stmt = stmt.where(LegalProvision.category.ilike(f"%{category}%"))
            if chapter:
                stmt = stmt.where(LegalProvision.chapter.ilike(f"%{chapter}%"))

            lexical_rows = (await db.execute(stmt)).scalars().all()
            for prov in lexical_rows:
                if prov.provision_uid not in results_by_uid:
                    matched_count = sum(
                        1 for tok in tokens if tok.lower() in prov.text_current.lower()
                    )
                    approx_score = 0.40 + 0.08 * matched_count
                    results_by_uid[prov.provision_uid] = _to_search_item(
                        prov, min(approx_score, 0.78)
                    )

    ranked = sorted(
        results_by_uid.values(),
        key=lambda item: item.similarity_score,
        reverse=True,
    )
    return ranked[:top_k]
