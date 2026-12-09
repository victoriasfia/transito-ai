from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import get_settings

settings = get_settings()

_engine_kwargs = {"echo": False, "future": True}
if not settings.database_url.startswith("sqlite"):
    # Pool enxuto ideal para planos gratuitos cloud (Render Free PostgreSQL)
    _engine_kwargs.update(
        {
            "pool_size": 3,
            "max_overflow": 2,
            "pool_pre_ping": True,
        }
    )

engine: AsyncEngine = create_async_engine(settings.database_url, **_engine_kwargs)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependência FastAPI que fornece sessão assíncrona de banco de dados."""
    async with AsyncSessionLocal() as session:
        yield session
