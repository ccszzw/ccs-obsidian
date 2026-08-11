from datetime import datetime

from pydantic import BaseModel


class DuplicateOut(BaseModel):
    id: int
    source_message_id: int
    target_message_id: int
    text_score: float
    image_score: float
    location_distance: float
    total_score: float
    ai_reason: str | None
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class DuplicateListOut(BaseModel):
    total: int
    items: list[DuplicateOut]
