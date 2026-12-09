
from pydantic import BaseModel, Field


class ProvisionSearchItem(BaseModel):
    provision_uid: str
    article_number: str
    article_heading: str
    chapter: str | None = None
    section: str | None = None
    category: str
    validity_status: str
    text_current: str
    amending_laws: list[str] = Field(default_factory=list)
    has_revoked_history: bool = False
    source_url: str
    similarity_score: float = Field(..., description="Similaridade semântica ou relevância")


class SemanticSearchResponse(BaseModel):
    query: str
    total: int
    only_active: bool = True
    results: list[ProvisionSearchItem]
