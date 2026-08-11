from datetime import datetime

from pydantic import BaseModel, Field


class MediaIn(BaseModel):
    media_type: str = Field(pattern="^(image|video)$")
    url: str
    thumbnail_url: str | None = None


class MediaOut(MediaIn):
    id: int

    model_config = {"from_attributes": True}


class MessageCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    content: str = Field(default="", max_length=5000)
    longitude: float = Field(ge=-180, le=180)
    latitude: float = Field(ge=-90, le=90)
    address_text: str = Field(default="", max_length=255)
    media: list[MediaIn] = Field(default_factory=list)
    client_msg_id: str | None = Field(default=None, max_length=36, description="客户端幂等键,防重复提交")


class MessageOut(BaseModel):
    id: int
    user_id: int
    title: str
    content: str
    longitude: float
    latitude: float
    address_text: str
    status: str
    merged_into_id: int | None
    ai_dup_status: str
    media: list[MediaOut] = Field(default_factory=list)
    distance: float | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class MessageListOut(BaseModel):
    total: int
    items: list[MessageOut]


class MessageDeleteResult(BaseModel):
    deleted: bool
    message_id: int
