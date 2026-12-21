import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    SmallInteger,
    Text,
    UniqueConstraint,
    Uuid,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.data_source import DataSource
from app.models.game_version import GameVersion


class Operator(Base):
    """Danh tính ổn định của nhân vật xuyên suốt các phiên bản dữ liệu."""

    __tablename__ = "operators"
    __table_args__ = (
        CheckConstraint(
            "length(btrim(external_id)) > 0",
            name="ck_operators_external_id_not_blank",
        ),
        CheckConstraint(
            r"external_id !~ '\s'",
            name="ck_operators_external_id_no_whitespace",
        ),
        Index("ix_operators_first_seen_version_id", "first_seen_version_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    external_id: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    first_seen_version_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("game_versions.id", ondelete="RESTRICT"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    first_seen_version: Mapped[GameVersion] = relationship()


class OperatorVersion(Base):
    """Thuộc tính của một nhân vật tại một phiên bản dữ liệu cụ thể."""

    __tablename__ = "operator_versions"
    __table_args__ = (
        UniqueConstraint(
            "operator_id",
            "game_version_id",
            name="uq_operator_versions_operator_game_version",
        ),
        CheckConstraint("rarity >= 1", name="ck_operator_versions_rarity_positive"),
        CheckConstraint(
            "length(btrim(element)) > 0",
            name="ck_operator_versions_element_not_blank",
        ),
        CheckConstraint(
            "length(btrim(profession)) > 0",
            name="ck_operator_versions_profession_not_blank",
        ),
        CheckConstraint(
            "length(btrim(weapon_type)) > 0",
            name="ck_operator_versions_weapon_type_not_blank",
        ),
        CheckConstraint(
            "availability IN ('active', 'removed')",
            name="ck_operator_versions_availability_valid",
        ),
        Index("ix_operator_versions_data_source_id", "data_source_id"),
        Index(
            "ix_operator_versions_version_filters",
            "game_version_id",
            "rarity",
            "element",
            "profession",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    operator_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("operators.id", ondelete="RESTRICT"), nullable=False
    )
    game_version_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("game_versions.id", ondelete="RESTRICT"), nullable=False
    )
    data_source_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("data_sources.id", ondelete="RESTRICT"), nullable=False
    )
    rarity: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    element: Mapped[str] = mapped_column(Text, nullable=False)
    profession: Mapped[str] = mapped_column(Text, nullable=False)
    weapon_type: Mapped[str] = mapped_column(Text, nullable=False)
    availability: Mapped[str] = mapped_column(
        Text, nullable=False, default="active", server_default=text("'active'")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    operator: Mapped[Operator] = relationship()
    game_version: Mapped[GameVersion] = relationship()
    data_source: Mapped[DataSource] = relationship()
