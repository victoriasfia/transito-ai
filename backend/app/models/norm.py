from datetime import UTC, datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.legal_provision import LegalProvision


def utc_now() -> datetime:
    return datetime.now(UTC)


class Norm(Base):
    """Representa um diploma normativo oficial (CTB, Resolução CONTRAN, Portaria SENATRAN)."""

    __tablename__ = "norms"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    official_number: Mapped[str] = mapped_column(String(180))
    title: Mapped[str] = mapped_column(String(255))
    norm_type: Mapped[str] = mapped_column(String(50), index=True)  # lei_federal | resolucao_contran | portaria_senatran
    issuing_body: Mapped[str] = mapped_column(String(120))
    published_date: Mapped[str | None] = mapped_column(String(32), nullable=True)
    validity_status: Mapped[str] = mapped_column(
        String(32), default="vigente", index=True
    )  # vigente | alterada | revogada
    source_url: Mapped[str] = mapped_column(Text)
    content_hash: Mapped[str] = mapped_column(String(64))
    collected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now
    )

    provisions: Mapped[list["LegalProvision"]] = relationship(
        "LegalProvision",
        back_populates="norm",
        cascade="all, delete-orphan",
    )
