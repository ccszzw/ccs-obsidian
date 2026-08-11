from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.database import get_db
from app.models.comment import Comment
from app.models.message import Message
from app.models.user import User
from app.schemas.comment import CommentCreate, CommentOut

router = APIRouter(prefix="/api/messages/{message_id}/comments", tags=["comments"])


@router.post("", response_model=CommentOut, status_code=201)
def create_comment(
    message_id: int,
    body: CommentCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if user.status == "muted":
        raise HTTPException(status_code=403, detail="您已被禁言,无法评论")
    message = db.get(Message, message_id)
    if message is None or message.status == "deleted":
        raise HTTPException(status_code=404, detail="留言不存在")
    comment = Comment(message_id=message_id, user_id=user.id, content=body.content)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


@router.get("")
def list_comments(
    message_id: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = (
        select(Comment)
        .where(Comment.message_id == message_id, Comment.status == "normal")
        .order_by(Comment.created_at.desc())
    )
    rows = db.execute(
        query.offset((page - 1) * page_size).limit(page_size)
    ).scalars()
    return [CommentOut.model_validate(c) for c in rows]
