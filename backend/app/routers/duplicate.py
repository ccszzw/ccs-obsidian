from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.database import get_db
from app.models.duplicate import DuplicateRecord
from app.models.message import Message
from app.models.user import User
from app.schemas.duplicate import DuplicateListOut, DuplicateOut

router = APIRouter(prefix="/api", tags=["duplicates"])


@router.get("/messages/{message_id}/duplicates", response_model=DuplicateListOut)
def get_duplicates(
    message_id: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    message = db.get(Message, message_id)
    if message is None:
        raise HTTPException(status_code=404, detail="留言不存在")

    base = (
        select(DuplicateRecord)
        .where(
            DuplicateRecord.source_message_id == message_id,
            DuplicateRecord.status != "ignored",
        )
        .order_by(DuplicateRecord.total_score.desc())
    )
    total = db.execute(select(func.count()).select_from(base.subquery())).scalar()
    rows = db.execute(
        base.offset((page - 1) * page_size).limit(page_size)
    ).scalars()
    return DuplicateListOut(
        total=total, items=[DuplicateOut.model_validate(r) for r in rows]
    )
