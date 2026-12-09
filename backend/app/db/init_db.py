from sqlalchemy.ext.asyncio import AsyncEngine

import app.models  # noqa: F401 - garante registro de todos os modelos
from app.db.base import Base


async def init_db_schema(target_engine: AsyncEngine) -> None:
    """Cria as tabelas caso ainda não existam (compatível com PostgreSQL e SQLite)."""
    async with target_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
