from typing import Literal

from pydantic import BaseModel, Field


class LegalSourceSchema(BaseModel):
    """Fonte documental estruturada retornada em cada resposta jurídica."""

    code: str = Field(..., description="Identificação do dispositivo (ex: Art. 218, III do CTB)")
    title: str = Field(..., description="Resumo ou ementa do dispositivo/infração")
    reference: str = Field(..., description="Diploma legal e status de vigência")
    excerpt: str | None = Field(None, description="Trecho literal oficial utilizado")
    source_url: str | None = Field(None, description="Link oficial direto no Planalto/órgão")
    validity_status: str = Field("vigente", description="Status temporal: vigente, alterada ou revogado")


class ChatHistoryItem(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatMessageRequest(BaseModel):
    conversation_id: str | None = Field(None, max_length=96)
    message: str = Field(..., min_length=1, max_length=4000)
    history: list[ChatHistoryItem] = Field(default_factory=list)
    response_style: Literal["detailed", "concise"] = "detailed"


class ChatMessageResponse(BaseModel):
    conversation_id: str
    message_id: str
    content: str
    sources: list[LegalSourceSchema] = Field(default_factory=list)
    tools_used: list[str] = Field(default_factory=list)
    has_sufficient_evidence: bool = True
    disclaimer: str = (
        "Informação de caráter educativo fundamentada na legislação oficial indexada. "
        "Não substitui orientação jurídica profissional ou consulta aos órgãos de trânsito (SENATRAN/DETRAN)."
    )


class FeedbackRequest(BaseModel):
    conversation_id: str
    message_id: str
    rating: Literal["up", "down"] | None = None
