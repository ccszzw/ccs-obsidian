from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Double, Enum, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

DupStatus = Enum("pending", "confirmed", "ignored", name="dup_status")


class DuplicateRecord(Base):
    __tablename__ = "duplicate_records"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    source_message_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("messages.id"), index=True
    )
    target_message_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("messages.id"), index=True
    )
    text_score: Mapped[float] = mapped_column(Double, default=0.0)
    image_score: Mapped[float] = mapped_column(Double, default=0.0)
    location_distance: Mapped[float] = mapped_column(Double, default=0.0)
    total_score: Mapped[float] = mapped_column(Double, default=0.0)
    ai_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(DupStatus, default="pending", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
