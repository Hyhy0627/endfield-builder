import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Text,
    Uuid,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.data_source import DataSource
from app.models.game_version import GameVersion


class SyncRun(Base):
    """Nhật ký mỗi lần nhập hoặc đồng bộ dữ liệu theo nguồn và phiên bản."""

    __tablename__ = "sync_runs"
    __table_args__ = (
        CheckConstraint(
            "length(btrim(status)) > 0",
            name="ck_sync_runs_status_not_blank",
        ),
        CheckConstraint(
            "records_read >= 0",
            name="ck_sync_runs_records_read_non_negative",
        ),
        CheckConstraint(
            "records_written >= 0",
            name="ck_sync_runs_records_written_non_negative",
        ),
        Index("ix_sync_runs_data_source_id", "data_source_id"),
        Index("ix_sync_runs_game_version_id", "game_version_id"),
        Index("ix_sync_runs_started_at", "started_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    data_source_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("data_sources.id", ondelete="RESTRICT"), nullable=False
    )
    game_version_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("game_versions.id", ondelete="RESTRICT"), nullable=True
    )
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    finished_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    status: Mapped[str] = mapped_column(Text, nullable=False)
    records_read: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default=text("0")
    )
    records_written: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default=text("0")
    )
    error_summary: Mapped[str | None] = mapped_column(Text, nullable=True)

    data_source: Mapped[DataSource] = relationship()
    game_version: Mapped[GameVersion | None] = relationship()
