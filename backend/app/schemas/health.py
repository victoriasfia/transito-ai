from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    environment: str
    database_connected: bool
    faiss_index_loaded: bool
    indexed_vectors: int
    llm_configured: bool
    llm_provider: str
