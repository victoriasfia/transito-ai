import re

from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.infraction import Infraction
from app.models.legal_provision import LegalProvision
from app.rag.retriever import retrieve_provisions
from app.schemas.infraction import InfractionItemSchema


def _to_schema(inf: Infraction) -> InfractionItemSchema:
    return InfractionItemSchema(
        infraction_uid=inf.infraction_uid,
        article_number=inf.article_number,
        article_code=inf.article_code,
        subdivision=inf.subdivision,
        conduct_description=inf.conduct_description,
        severity=inf.severity,
        points=inf.points,
        multiplier=inf.multiplier,
        base_fine_brl=inf.base_fine_brl,
        final_fine_brl=inf.final_fine_brl,
        penalties_raw=inf.penalties_raw,
        administrative_measures_raw=inf.administrative_measures_raw,
        is_self_suspending=inf.is_self_suspending,
        category=inf.category,
        validity_status=inf.validity_status,
        source_url=inf.source_url,
    )


async def query_infractions(
    db: AsyncSession,
    q: str | None = None,
    article: str | None = None,
    severity: str | None = None,
    category: str | None = None,
    self_suspending: bool | None = None,
    limit: int = 15,
) -> list[InfractionItemSchema]:
    """
    Consulta infrações combinando filtros determinísticos SQL (artigo, gravidade, categoria)
    com recuperação semântica para descrições de situações em linguagem coloquial.
    """
    filters = [Infraction.validity_status == "vigente"]

    if article:
        clean_art = re.sub(r"^art(?:igo|\.)?\s*", "", article.strip(), flags=re.IGNORECASE)
        clean_art = clean_art.replace("º", "").replace("°", "").strip().upper()
        if clean_art:
            filters.append(Infraction.article_number == clean_art)

    if severity:
        norm_sev = (
            severity.strip()
            .lower()
            .replace("í", "i")
            .replace("é", "e")
        )
        filters.append(Infraction.severity == norm_sev)

    if category:
        filters.append(Infraction.category.ilike(f"%{category.strip()}%"))

    if self_suspending is not None:
        filters.append(Infraction.is_self_suspending == self_suspending)

    collected: dict[str, InfractionItemSchema] = {}

    if q and q.strip():
        cleaned_q = q.strip()
        # Se a query menciona número de artigo diretamente
        art_match = re.search(r"\b(\d{3}(?:-[A-Za-z])?)\b", cleaned_q)
        tokens = [
            tok for tok in re.split(r"\W+", cleaned_q) if len(tok) >= 4
        ][:5]

        sql_or_clauses = []
        if art_match:
            sql_or_clauses.append(
                Infraction.article_number == art_match.group(1).upper()
            )
        if tokens:
            # Exige todos os tokens relevantes ou busca parcial
            sql_or_clauses.append(
                and_(*[Infraction.conduct_description.ilike(f"%{t}%") for t in tokens])
            )

        if sql_or_clauses:
            stmt = (
                select(Infraction)
                .where(*filters, or_(*sql_or_clauses))
                .limit(limit)
            )
            rows = (await db.execute(stmt)).scalars().all()
            for inf in rows:
                collected[inf.infraction_uid] = _to_schema(inf)

        # Complementa com busca semântica no Capítulo XV quando a descrição é coloquial
        if len(collected) < min(limit, 5):
            sem_provs = await retrieve_provisions(
                db=db,
                query=cleaned_q,
                top_k=5,
                only_active=True,
                chapter="CAPÍTULO XV",
            )
            sem_uids = [p.provision_uid for p in sem_provs if p.similarity_score >= 0.36]
            if sem_uids:
                stmt = (
                    select(Infraction)
                    .join(LegalProvision, Infraction.provision_id == LegalProvision.id)
                    .where(*filters, LegalProvision.provision_uid.in_(sem_uids))
                    .limit(limit)
                )
                sem_rows = (await db.execute(stmt)).scalars().all()
                # Preserva a ordem semântica dos artigos recuperados
                uid_rank = {uid: idx for idx, uid in enumerate(sem_uids)}
                sem_rows_sorted = sorted(
                    sem_rows,
                    key=lambda r: uid_rank.get(f"CTB:ART-{r.article_number}", 99),
                )
                for inf in sem_rows_sorted:
                    if inf.infraction_uid not in collected:
                        collected[inf.infraction_uid] = _to_schema(inf)
                    if len(collected) >= limit:
                        break
    else:
        stmt = (
            select(Infraction)
            .where(*filters)
            .order_by(Infraction.id)
            .limit(limit)
        )
        rows = (await db.execute(stmt)).scalars().all()
        for inf in rows:
            collected[inf.infraction_uid] = _to_schema(inf)

    return list(collected.values())[:limit]
