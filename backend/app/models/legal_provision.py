from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.infraction import Infraction
    from app.models.norm import Norm


def utc_now() -> datetime:
    return datetime.now(UTC)


class LegalProvision(Base):
    """Representa um dispositivo legal (Artigo estruturado com caput, incisos e parágrafos)."""

    __tablename__ = "legal_provisions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    norm_id: Mapped[int] = mapped_column(
        ForeignKey("norms.id", ondelete="CASCADE"), index=True
    )
    provision_uid: Mapped[str] = mapped_column(String(96), unique=True, index=True)
    article_number: Mapped[str] = mapped_column(String(24), index=True)  # Ex: "218", "165-A"
    article_heading: Mapped[str] = mapped_column(String(48))  # Ex: "Art. 218"
    chapter: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    section: Mapped[str | None] = mapped_column(String(255), nullable=True)
    category: Mapped[str] = mapped_column(String(80), default="Geral", index=True)

    # Texto normativo atualmente em vigor (sem trechos tachados/revogados)
    text_current: Mapped[str] = mapped_column(Text)

    # Texto enriquecido utilizado na geração de embeddings semânticos
    embedding_text: Mapped[str] = mapped_column(Text)

    # Histórico de redações anteriores ou revogadas extraídas do HTML (<strike>)
    revoked_versions: Mapped[list[dict[str, Any]]] = mapped_column(
        JSON, default=list
    )

    # Leis que alteraram ou incluíram redação neste dispositivo
    amending_laws: Mapped[list[str]] = mapped_column(JSON, default=list)

    # Status temporal: vigente | revogado | vetado
    validity_status: Mapped[str] = mapped_column(
        String(24), default="vigente", index=True
    )

    source_anchor: Mapped[str | None] = mapped_column(String(64), nullable=True)
    source_url: Mapped[str] = mapped_column(Text)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )

    norm: Mapped["Norm"] = relationship("Norm", back_populates="provisions")
    infractions: Mapped[list["Infraction"]] = relationship(
        "Infraction",
        back_populates="provision",
        cascade="all, delete-orphan",
    )
