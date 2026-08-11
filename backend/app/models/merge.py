from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class MergeRecord(Base):
    __tablename__ = "merge_records"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    primary_message_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("messages.id"), index=True
    )
    merged_message_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("messages.id"), index=True
    )
    admin_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
