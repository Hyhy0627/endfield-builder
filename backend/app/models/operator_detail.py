import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint, DateTime, ForeignKey, Index, Integer, Numeric, Text,
    UniqueConstraint, Uuid, func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.operator import OperatorVersion


class OperatorLocalization(Base):
    __tablename__ = "operator_localizations"
    __table_args__ = (
        UniqueConstraint("operator_version_id", "locale", name="uq_operator_localizations_version_locale"),
        CheckConstraint("btrim(locale) <> ''", name="ck_operator_localizations_locale_not_blank"),
        CheckConstraint("btrim(name) <> ''", name="ck_operator_localizations_name_not_blank"),
        Index("ix_operator_localizations_locale_name", "locale", "name"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    operator_version_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("operator_versions.id", ondelete="RESTRICT")
    )
    locale: Mapped[str] = mapped_column(Text)
    name: Mapped[str] = mapped_column(Text)
    description: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    operator_version: Mapped[OperatorVersion] = relationship()


class OperatorStat(Base):
    __tablename__ = "operator_stats"
    __table_args__ = (
        UniqueConstraint("operator_version_id", "level", name="uq_operator_stats_version_level"),
        CheckConstraint("level >= 1", name="ck_operator_stats_level_positive"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    operator_version_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("operator_versions.id", ondelete="RESTRICT")
    )
    level: Mapped[int] = mapped_column(Integer)
    hp: Mapped[Decimal | None] = mapped_column(Numeric)
    atk: Mapped[Decimal | None] = mapped_column(Numeric)
    defense: Mapped[Decimal | None] = mapped_column("def", Numeric)
    extra: Mapped[dict | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    operator_version: Mapped[OperatorVersion] = relationship()
