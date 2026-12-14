import os
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Limita arenas de threads de CPU (essencial para respeitar 512MB no Render Free)
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DEFAULT_ALLOWED_ORIGINS = (
    "http://localhost:5173,"
    "http://127.0.0.1:5173,"
    "https://transito-ai-47s8.onrender.com"
)


class Settings(BaseSettings):
    """Configurações centralizadas da aplicação carregadas via variáveis de ambiente."""

    model_config = SettingsConfigDict(
        env_file=(str(PROJECT_ROOT / ".env"), ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "TrânsitoAI API"
    app_version: str = "0.1.0"
    app_env: str = "development"  # development | production | test
    app_port: int = 8000
    cors_origins: str = DEFAULT_ALLOWED_ORIGINS
    cors_origin_regex: str | None = None

    # Auto-ingestão no startup caso o banco PostgreSQL esteja vazio (essencial no Render Free sem Shell)
    auto_bootstrap_on_startup: bool = True

    # Banco de dados (compatível com PostgreSQL via Podman, Render, Neon ou SQLite em testes)
    database_url: str = (
        "postgresql+asyncpg://transito:transito_dev_pwd@127.0.0.1:5432/transito_ai"
    )

    # Fonte oficial inicial (Planalto)
    ctb_source_url: str = (
        "https://www.planalto.gov.br/ccivil_03/leis/l9503compilado.htm"
    )
    data_dir: Path = PROJECT_ROOT / "data"

    # RAG — 'sentence_transformers' (local / >= 2GB RAM) ou 'lsa' (Render Free 512MB RAM)
    embedding_backend: Literal["sentence_transformers", "lsa"] = "sentence_transformers"
    embedding_model: str = (
        "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    )
    embedding_quantize_int8: bool = True
    rag_top_k: int = 5
    rag_min_score: float = 0.22

    # LLM — GroqCloud
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    llm_temperature: float = 0.0
    llm_max_tokens: int = 1400

    @field_validator("database_url", mode="before")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        """Converte URLs postgres:// ou postgresql:// do Render para postgresql+asyncpg://."""
        if not isinstance(value, str):
            return value
        cleaned = value.strip()
        if cleaned.startswith("postgres://"):
            return cleaned.replace("postgres://", "postgresql+asyncpg://", 1)
        if cleaned.startswith("postgresql://") and "+asyncpg" not in cleaned:
            return cleaned.replace("postgresql://", "postgresql+asyncpg://", 1)
        return cleaned

    @property
    def cors_origin_list(self) -> list[str]:
        raw = (self.cors_origins or "").strip()
        if raw == "*":
            return ["*"]

        # Mescla origens configuradas com as origens padrão (evita bloqueio se CORS_ORIGINS vier vazio no Render)
        combined = f"{raw},{DEFAULT_ALLOWED_ORIGINS}" if raw else DEFAULT_ALLOWED_ORIGINS
        origins: list[str] = []
        for item in combined.split(","):
            cleaned = item.strip().rstrip("/")
            if cleaned and cleaned not in origins:
                origins.append(cleaned)
        return origins

    @property
    def raw_data_dir(self) -> Path:
        path = self.data_dir / "raw"
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def indices_dir(self) -> Path:
        path = self.data_dir / "indices"
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def has_groq_key(self) -> bool:
        key = (self.groq_api_key or "").strip()
        return bool(key) and key != "coloque_sua_chave_groq_aqui"


@lru_cache
def get_settings() -> Settings:
    return Settings()
