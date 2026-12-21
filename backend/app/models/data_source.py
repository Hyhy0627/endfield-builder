import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class DataSource(Base):
    """Nguồn gốc dữ liệu đã xác minh hoặc nguồn mẫu dùng cho nhập lô."""

    __tablename__ = "data_sources"
    __table_args__ = (
        CheckConstraint(
            "length(btrim(name)) > 0",
            name="ck_data_sources_name_not_blank",
        ),
        CheckConstraint(
            "length(btrim(kind)) > 0",
            name="ck_data_sources_kind_not_blank",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    kind: Mapped[str] = mapped_column(Text, nullable=False)
    url: Mapped[str | None] = mapped_column(Text, nullable=True)
    terms_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
