import argparse
import asyncio
import logging
import resource
import time
from datetime import datetime

from sqlalchemy import delete, select

from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.init_db import init_db_schema
from app.db.session import AsyncSessionLocal, engine
from app.ingestion.planalto_collector import fetch_ctb_from_planalto
from app.models.infraction import Infraction
from app.models.legal_provision import LegalProvision
from app.models.norm import Norm
from app.processing.ctb_parser import parse_ctb_html
from app.processing.infraction_extractor import extract_infractions_from_provisions
from app.rag.embedder import get_embedder
from app.rag.vector_store import get_vector_store

logger = logging.getLogger("scripts.ingest_ctb")


def get_peak_rss_mb() -> float:
    # ru_maxrss em Linux é reportado em kilobytes
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


async def run_ingestion(force_download: bool = False) -> None:
    settings = get_settings()
    configure_logging(settings.app_env)
    t0 = time.perf_counter()

    logger.info("1/5 Inicializando schema do banco de dados...")
    await init_db_schema(engine)

    logger.info("2/5 Obtendo documento oficial do CTB (Planalto)...")
    html_text, doc_meta = fetch_ctb_from_planalto(
        source_url=settings.ctb_source_url,
        raw_dir=settings.raw_data_dir,
        force_download=force_download,
    )

    logger.info("3/5 Executando parser jurídico estrutural e extrator de infrações...")
    parsed_provisions = parse_ctb_html(html_text, doc_meta.source_url)
    extracted_infractions = extract_infractions_from_provisions(parsed_provisions)

    active_count = sum(1 for p in parsed_provisions if p.validity_status == "vigente")
    logger.info(
        "Dispositivos extraídos: %d total (%d vigentes) | Infrações estruturadas: %d",
        len(parsed_provisions),
        active_count,
        len(extracted_infractions),
    )

    logger.info("4/5 Persistindo normas, artigos e infrações no PostgreSQL...")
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

    logger.info("5/5 Gerando embeddings SentenceTransformers e construindo índice FAISS...")
    active_provisions = [
        p for p in parsed_provisions if p.validity_status == "vigente"
    ]
    texts_to_embed = [p.embedding_text for p in active_provisions]
    uids_to_index = [p.provision_uid for p in active_provisions]

    embedder = get_embedder()
    vectors = embedder.encode(texts_to_embed, batch_size=24)

    store = get_vector_store()
    store.build_and_save(vectors, uids_to_index)

    await engine.dispose()
    elapsed = time.perf_counter() - t0
    logger.info(
        "Ingestão e indexação concluídas em %.1fs! Pico de RAM (RSS): %.1f MB",
        elapsed,
        get_peak_rss_mb(),
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Coleta, processa e indexa o CTB no PostgreSQL e no FAISS."
    )
    parser.add_argument(
        "--force-download",
        action="store_true",
        help="Força novo download do HTML oficial no Planalto.",
    )
    args = parser.parse_args()
    asyncio.run(run_ingestion(force_download=args.force_download))


if __name__ == "__main__":
    main()
