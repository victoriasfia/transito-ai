from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.db.session import get_db
from app.rag.vector_store import get_vector_store
from app.schemas.health import HealthResponse

router = APIRouter(tags=["Monitoramento"])


@router.get("/health", response_model=HealthResponse)
async def health_check(db: AsyncSession = Depends(get_db)) -> HealthResponse:
    settings = get_settings()
    db_ok = False
    try:
        await db.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False

    store = get_vector_store()
    faiss_ok = store.load_if_exists()

    return HealthResponse(
        status="ok" if db_ok else "degraded",
        environment=settings.app_env,
        database_connected=db_ok,
        faiss_index_loaded=faiss_ok,
        indexed_vectors=store.total_vectors,
        llm_configured=settings.has_groq_key,
        llm_provider=f"groq ({settings.groq_model})"
        if settings.has_groq_key
        else "extractive_rag_fallback",
    )
