
from pydantic import BaseModel


class InfractionItemSchema(BaseModel):
    infraction_uid: str
    article_number: str
    article_code: str
    subdivision: str | None = None
    conduct_description: str
    severity: str
    points: int
    multiplier: int
    base_fine_brl: float
    final_fine_brl: float
    penalties_raw: str
    administrative_measures_raw: str | None = None
    is_self_suspending: bool
    category: str
    validity_status: str
    source_url: str


class InfractionListResponse(BaseModel):
    total: int
    results: list[InfractionItemSchema]
