import asyncio
import logging
from datetime import datetime

from sqlalchemy import delete, func, select

from app.core.config import Settings
from app.db.session import AsyncSessionLocal
from app.ingestion.planalto_collector import fetch_ctb_from_planalto
from app.models.infraction import Infraction
from app.models.legal_provision import LegalProvision
from app.models.norm import Norm
from app.processing.ctb_parser import parse_ctb_html
from app.processing.infraction_extractor import extract_infractions_from_provisions
from app.rag.embedder import get_embedder
from app.rag.vector_store import get_vector_store

logger = logging.getLogger(__name__)


async def ingest_ctb_into_database(
    settings: Settings,
    force_download: bool = False,
) -> tuple[int, int]:
    """Baixa (ou lê do cache), faz parsing do CTB e persiste normas, artigos e infrações no PostgreSQL."""
    html_text, doc_meta = await asyncio.to_thread(
        fetch_ctb_from_planalto,
        settings.ctb_source_url,
        settings.raw_data_dir,
        force_download,
    )
    parsed_provisions = await asyncio.to_thread(
        parse_ctb_html, html_text, doc_meta.source_url
    )
    extracted_infractions = await asyncio.to_thread(
        extract_infractions_from_provisions, parsed_provisions
    )

    async with AsyncSessionLocal() as session:
        existing_norm = (
            await session.execute(
                select(Norm).where(Norm.code == doc_meta.norm_code)
            )
        ).scalar_one_or_none()

        collected_dt = datetime.fromisoformat(doc_meta.collected_at)

        if existing_norm is None:
            norm = Norm(
                code=doc_meta.norm_code,
                official_number=doc_meta.official_number,
                title=doc_meta.title,
                norm_type="lei_federal",
                issuing_body=doc_meta.issuing_body,
                published_date=doc_meta.published_date,
                validity_status="vigente",
                source_url=doc_meta.source_url,
                content_hash=doc_meta.content_hash,
                collected_at=collected_dt,
            )
            session.add(norm)
            await session.flush()
        else:
            norm = existing_norm
            norm.content_hash = doc_meta.content_hash
            norm.collected_at = collected_dt
            norm.source_url = doc_meta.source_url
            await session.execute(
                delete(LegalProvision).where(LegalProvision.norm_id == norm.id)
            )
            await session.flush()

        uid_to_db_id: dict[str, int] = {}
        for prov in parsed_provisions:
            db_prov = LegalProvision(
                norm_id=norm.id,
                provision_uid=prov.provision_uid,
                article_number=prov.article_number,
                article_heading=prov.article_heading,
                chapter=prov.chapter,
                section=prov.section,
                category=prov.category,
                text_current=prov.text_current,
                embedding_text=prov.embedding_text,
                revoked_versions=prov.revoked_versions,
                amending_laws=prov.amending_laws,
                validity_status=prov.validity_status,
                source_anchor=prov.source_anchor,
                source_url=prov.source_url,
                sort_order=prov.sort_order,
            )
            session.add(db_prov)
            await session.flush()
            uid_to_db_id[prov.provision_uid] = db_prov.id

        for inf in extracted_infractions:
            prov_id = uid_to_db_id.get(inf.provision_uid)
            if prov_id is None:
                continue
            session.add(
                Infraction(
                    provision_id=prov_id,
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
            )

        await session.commit()

    return len(parsed_provisions), len(extracted_infractions)


async def rebuild_faiss_from_database() -> int:
    """Reconstrói o índice FAISS diretamente a partir dos dispositivos vigentes salvos no PostgreSQL."""
    async with AsyncSessionLocal() as session:
        rows = (
            await session.execute(
                select(LegalProvision.provision_uid, LegalProvision.embedding_text)
                .where(LegalProvision.validity_status == "vigente")
                .order_by(LegalProvision.sort_order)
            )
        ).all()

    if not rows:
        return 0

    uids = [r[0] for r in rows]
    texts = [r[1] for r in rows]

    embedder = get_embedder()
    vectors = await asyncio.to_thread(embedder.fit_and_encode, texts)

    store = get_vector_store()
    await asyncio.to_thread(store.build_and_save, vectors, uids)
    return len(uids)


async def ensure_knowledge_base_ready(settings: Settings) -> None:
    """
    Garante que tanto o PostgreSQL quanto o índice FAISS estejam prontos no startup.
    Resolve automaticamente:
    1) Primeiro deploy no Render Free (onde não há Shell para rodar scripts manuais).
    2) Reinício após hibernação de 15 min no Render Free (onde o disco local é efêmero).
    """
    if settings.app_env == "test" or not settings.auto_bootstrap_on_startup:
        return

    async with AsyncSessionLocal() as session:
        count = (
            await session.execute(select(func.count(LegalProvision.id)))
        ).scalar_one()

    if count == 0:
        logger.info(
            "Banco PostgreSQL vazio detectado — iniciando ingestão automática do CTB (Planalto)..."
        )
        prov_count, inf_count = await ingest_ctb_into_database(settings)
        logger.info(
            "Ingestão automática concluída (%d artigos, %d infrações).",
            prov_count,
            inf_count,
        )

    store = get_vector_store()
    if not store.load_if_exists():
        logger.info("Construindo índice vetorial FAISS a partir do PostgreSQL...")
        indexed = await rebuild_faiss_from_database()
        logger.info("Índice FAISS pronto com %d dispositivos vigentes.", indexed)
