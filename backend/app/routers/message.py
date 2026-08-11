from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query
from fastapi.responses import JSONResponse
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.database import get_db
from app.models.comment import Comment
from app.models.message import Message, MessageMedia
from app.models.user import User
from app.schemas.comment import CommentCreate, CommentOut
from app.schemas.message import (
    MediaOut,
    MessageCreate,
    MessageDeleteResult,
    MessageListOut,
    MessageOut,
)
from app.services.dup_detection import run_duplicate_detection_background
from app.utils.geo import haversine_distance

router = APIRouter(prefix="/api/messages", tags=["messages"])


def _to_message_out(db: Session, message: Message) -> MessageOut:
    media = db.execute(
        select(MessageMedia).where(MessageMedia.message_id == message.id).order_by(MessageMedia.id)
    ).scalars()
    return MessageOut(
        id=message.id,
        user_id=message.user_id,
        title=message.title,
        content=message.content,
        longitude=message.longitude,
        latitude=message.latitude,
        address_text=message.address_text,
        status=message.status,
        merged_into_id=message.merged_into_id,
        ai_dup_status=message.ai_dup_status,
        media=[MediaOut.model_validate(m) for m in media],
        created_at=message.created_at,
    )


@router.post("", response_model=MessageOut, status_code=201)
def create_message(
    body: MessageCreate,
    background_tasks: BackgroundTasks,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if user.status == "muted":
        raise HTTPException(status_code=403, detail="您已被禁言,无法发布留言")

    # 幂等键查重:同一用户同一 client_msg_id 视为同一次提交,直接返回已有留言
    def find_existing():
        if not body.client_msg_id:
            return None
        return db.execute(
            select(Message).where(
                Message.user_id == user.id,
                Message.client_msg_id == body.client_msg_id,
            )
        ).scalar_one_or_none()

    existing = find_existing()
    if existing is not None:
        return JSONResponse(
            status_code=200,
            content=_to_message_out(db, existing).model_dump(mode="json"),
        )

    message = Message(
        user_id=user.id,
        client_msg_id=body.client_msg_id,
        title=body.title,
        content=body.content,
        longitude=body.longitude,
        latitude=body.latitude,
        address_text=body.address_text,
    )
    db.add(message)
    db.flush()
    try:
        for m in body.media:
            db.add(MessageMedia(message_id=message.id, media_type=m.media_type, url=m.url, thumbnail_url=m.thumbnail_url))
        db.commit()
    except IntegrityError:
        # 并发重复提交:唯一约束兜底,回滚后返回已存在的留言
        db.rollback()
        existing = find_existing()
        if existing is not None:
            return JSONResponse(
                status_code=200,
                content=_to_message_out(db, existing).model_dump(mode="json"),
            )
        raise
    db.refresh(message)
    background_tasks.add_task(run_duplicate_detection_background, message.id)
    return _to_message_out(db, message)


@router.get("", response_model=MessageListOut)
def list_messages(
    lat: float | None = Query(default=None),
    lng: float | None = Query(default=None),
    radius: float = Query(default=5000, ge=0),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = (
        select(Message)
        .where(Message.status == "active")
        .order_by(Message.created_at.desc())
    )
    if lat is not None and lng is not None:
        # 简单经纬度包围盒粗筛,精确距离在 Python 层计算
        dlat = radius / 111320.0
        dlng = radius / (111320.0 * max(0.1, abs(__import__("math").cos(__import__("math").radians(lat)))))
        query = query.where(
            Message.latitude.between(lat - dlat, lat + dlat),
            Message.longitude.between(lng - dlng, lng + dlng),
        )
    total = db.execute(select(func.count()).select_from(query.subquery())).scalar()
    rows = db.execute(
        query.offset((page - 1) * page_size).limit(page_size)
    ).scalars()

    items = [_to_message_out(db, m) for m in rows]
    if lat is not None and lng is not None:
        items.sort(key=lambda m: haversine_distance(lat, lng, m.latitude, m.longitude))
        for m in items:
            m.distance = haversine_distance(lat, lng, m.latitude, m.longitude)
    return MessageListOut(total=total, items=items)


@router.get("/my", response_model=MessageListOut)
def my_messages(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.execute(
            select(Message)
            .where(Message.user_id == user.id, Message.status != "deleted")
            .order_by(Message.created_at.desc())
        )
        .scalars()
        .all()
    )
    return MessageListOut(total=len(rows), items=[_to_message_out(db, m) for m in rows])


@router.get("/{message_id}", response_model=MessageOut)
def get_message(message_id: int, db: Session = Depends(get_db)):
    message = db.get(Message, message_id)
    if message is None or message.status == "deleted":
        raise HTTPException(status_code=404, detail="留言不存在")
    return _to_message_out(db, message)


@router.delete("/{message_id}", response_model=MessageDeleteResult)
def delete_message(
    message_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    message = db.get(Message, message_id)
    if message is None or message.status == "deleted":
        raise HTTPException(status_code=404, detail="留言不存在")
    if message.user_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="只能删除本人留言")
    message.status = "deleted"
    db.commit()
    return MessageDeleteResult(deleted=True, message_id=message_id)
