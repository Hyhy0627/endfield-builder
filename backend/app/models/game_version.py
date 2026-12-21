import uuid
from datetime import date, datetime

from sqlalchemy import Boolean, CheckConstraint, Date, DateTime, Text, Uuid, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class GameVersion(Base):
    """Phiên bản dữ liệu game (phân biệt dữ liệu mẫu qua is_sample)."""

    __tablename__ = "game_versions"
    __table_args__ = (
        CheckConstraint(
            "length(btrim(version_code)) > 0",
            name="ck_game_versions_version_code_not_blank",
        ),
        CheckConstraint(
            "length(btrim(status)) > 0",
            name="ck_game_versions_status_not_blank",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    version_code: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    release_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(
        Text, nullable=False, default="active", server_default=text("'active'")
    )
    is_sample: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=text("false")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
