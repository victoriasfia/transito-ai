import argparse
import asyncio
import logging
import resource
import time

from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.bootstrap import ingest_ctb_into_database, rebuild_faiss_from_database
from app.db.init_db import init_db_schema
from app.db.session import engine

logger = logging.getLogger("scripts.ingest_ctb")


def get_peak_rss_mb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


async def run_ingestion(force_download: bool = False) -> None:
    settings = get_settings()
    configure_logging(settings.app_env)
    t0 = time.perf_counter()

    logger.info("1/3 Inicializando schema do banco de dados...")
    await init_db_schema(engine)

    logger.info("2/3 Coletando, processando e persistindo CTB no PostgreSQL...")
    prov_count, inf_count = await ingest_ctb_into_database(
        settings, force_download=force_download
    )
    logger.info("Persistidos: %d dispositivos | %d infrações", prov_count, inf_count)

    logger.info(
        "3/3 Construindo índice vetorial FAISS (backend=%s)...",
        settings.embedding_backend,
    )
    indexed = await rebuild_faiss_from_database()

    await engine.dispose()
    elapsed = time.perf_counter() - t0
    logger.info(
        "Concluído em %.1fs (%d vetores)! Pico de RAM (RSS): %.1f MB",
        elapsed,
        indexed,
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
