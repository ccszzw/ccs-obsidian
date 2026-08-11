from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.auth import UserOut
from app.schemas.comment import CommentOut


class MergeRequest(BaseModel):
    primary_message_id: int
    merged_message_id: int


class MergeResult(BaseModel):
    merged: bool
    primary_message_id: int
    merged_message_id: int
    merged_at: datetime


class MuteRequest(BaseModel):
    user_id: int
    muted_until: datetime | None = None
    reason: str = Field(default="", max_length=255)


class AdminActionResult(BaseModel):
    success: bool
    detail: str


class AdminUserListOut(BaseModel):
    total: int
    items: list[UserOut]


class AdminCommentListOut(BaseModel):
    total: int
    items: list[CommentOut]
