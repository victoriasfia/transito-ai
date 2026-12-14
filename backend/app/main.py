import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_v1_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.init_db import init_db_schema
from app.db.session import engine
from app.rag.vector_store import get_vector_store

settings = get_settings()
configure_logging(settings.app_env)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    logger.info("Inicializando TrânsitoAI API (env=%s)", settings.app_env)
    await init_db_schema(engine)
    store = get_vector_store()
    if store.load_if_exists():
        logger.info("Índice vetorial FAISS pronto (%d dispositivos).", store.total_vectors)
    else:
        logger.warning(
            "Índice FAISS ainda não encontrado em %s. Execute `python -m scripts.ingest_ctb`.",
            settings.indices_dir,
        )
    yield
    await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "API de Inteligência Artificial, RAG (FAISS + SentenceTransformers) e "
        "Function Calling para consulta fundamentada à legislação de trânsito brasileira (CTB)."
    ),
    lifespan=lifespan,
)

_cors_origins = settings.cors_origin_list
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_origin_regex=settings.cors_origin_regex or None,
    allow_credentials=(_cors_origins != ["*"]),
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_v1_router)


@app.get("/", tags=["Raiz"])
async def root() -> dict[str, str]:
    return {
        "service": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/api/v1/health",
    }
