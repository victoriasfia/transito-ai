from datetime import UTC, datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.legal_provision import LegalProvision


def utc_now() -> datetime:
    return datetime.now(UTC)


class Infraction(Base):
    """Catálogo estruturado de infrações de trânsito extraídas do Capítulo XV do CTB."""

    __tablename__ = "infractions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    provision_id: Mapped[int] = mapped_column(
        ForeignKey("legal_provisions.id", ondelete="CASCADE"), index=True
    )
    infraction_uid: Mapped[str] = mapped_column(String(96), unique=True, index=True)
    article_number: Mapped[str] = mapped_column(String(24), index=True)
    article_code: Mapped[str] = mapped_column(String(64), index=True)  # Ex: "Art. 218, III"
    subdivision: Mapped[str | None] = mapped_column(String(48), nullable=True)

    conduct_description: Mapped[str] = mapped_column(Text)
    severity: Mapped[str] = mapped_column(
        String(24), index=True
    )  # leve | media | grave | gravissima
    points: Mapped[int] = mapped_column(Integer)
    multiplier: Mapped[int] = mapped_column(Integer, default=1)
    base_fine_brl: Mapped[float] = mapped_column(Float)
    final_fine_brl: Mapped[float] = mapped_column(Float)

    penalties_raw: Mapped[str] = mapped_column(Text)
    administrative_measures_raw: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )
    is_self_suspending: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    category: Mapped[str] = mapped_column(String(80), default="Infrações", index=True)
    validity_status: Mapped[str] = mapped_column(
        String(24), default="vigente", index=True
    )
    source_url: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )

    provision: Mapped["LegalProvision"] = relationship(
        "LegalProvision", back_populates="infractions"
    )
