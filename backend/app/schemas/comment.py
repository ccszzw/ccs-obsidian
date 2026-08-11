from datetime import datetime

from pydantic import BaseModel, Field


class CommentCreate(BaseModel):
    content: str = Field(min_length=1, max_length=500)


class CommentOut(BaseModel):
    id: int
    message_id: int
    user_id: int
    content: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}
