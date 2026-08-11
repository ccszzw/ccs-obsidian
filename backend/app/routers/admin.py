from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.security import get_current_admin
from app.database import get_db
from app.models.admin_log import AdminLog
from app.models.comment import Comment
from app.models.duplicate import DuplicateRecord
from app.models.merge import MergeRecord
from app.models.message import Message
from app.models.user import User
from app.schemas.admin import (
    AdminActionResult,
    AdminCommentListOut,
    AdminUserListOut,
    MergeRequest,
    MergeResult,
    MuteRequest,
)
from app.schemas.auth import UserOut
from app.schemas.comment import CommentOut
from app.schemas.duplicate import DuplicateListOut, DuplicateOut
from app.schemas.message import MessageListOut
from app.routers.message import _to_message_out

router = APIRouter(prefix="/api/admin", tags=["admin"])


def _log(db: Session, admin: User, action: str, target_type: str, target_id: int):
    db.add(AdminLog(admin_id=admin.id, action=action, target_type=target_type, target_id=target_id))
    db.commit()


@router.get("/duplicates", response_model=DuplicateListOut)
def list_pending_duplicates(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    base = (
        select(DuplicateRecord)
        .where(DuplicateRecord.status == "pending")
        .order_by(DuplicateRecord.total_score.desc())
    )
    total = db.execute(select(func.count()).select_from(base.subquery())).scalar()
    rows = db.execute(
        base.offset((page - 1) * page_size).limit(page_size)
    ).scalars()
    return DuplicateListOut(total=total, items=[DuplicateOut.model_validate(r) for r in rows])


@router.post("/duplicates/{record_id}/ignore", response_model=AdminActionResult)
def ignore_duplicate(
    record_id: int,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    record = db.get(DuplicateRecord, record_id)
    if record is None:
        raise HTTPException(status_code=404, detail="记录不存在")
    record.status = "ignored"
    _log(db, admin, "ignore_duplicate", "duplicate_record", record_id)
    db.commit()
    return AdminActionResult(success=True, detail="已忽略该重复提醒")


@router.post("/merge", response_model=MergeResult)
def merge_messages(
    body: MergeRequest,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    if body.primary_message_id == body.merged_message_id:
        raise HTTPException(status_code=400, detail="不能合并自身")
    primary = db.get(Message, body.primary_message_id)
    merged = db.get(Message, body.merged_message_id)
    if primary is None or merged is None:
        raise HTTPException(status_code=404, detail="留言不存在")

    merged.status = "merged"
    merged.merged_into_id = primary.id
    db.add(MergeRecord(
        primary_message_id=primary.id,
        merged_message_id=merged.id,
        admin_id=admin.id,
    ))
    # 相关重复记录标记为已确认
    for rec in db.execute(
        select(DuplicateRecord).where(
            or_(
                DuplicateRecord.source_message_id == merged.id,
                DuplicateRecord.target_message_id == merged.id,
            )
        )
    ).scalars():
        rec.status = "confirmed"
    _log(db, admin, "merge", "message", merged.id)
    db.commit()
    return MergeResult(
        merged=True,
        primary_message_id=primary.id,
        merged_message_id=merged.id,
        merged_at=datetime.now(),
    )


@router.get("/messages", response_model=MessageListOut)
def admin_list_messages(
    keyword: str = Query(default="", max_length=50),
    status: str = Query(default=""),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    query = select(Message).order_by(Message.created_at.desc())
    if keyword:
        like = f"%{keyword}%"
        query = query.where(or_(Message.title.like(like), Message.content.like(like)))
    if status:
        query = query.where(Message.status == status)
    total = db.execute(select(func.count()).select_from(query.subquery())).scalar()
    rows = db.execute(
        query.offset((page - 1) * page_size).limit(page_size)
    ).scalars()
    return MessageListOut(total=total, items=[_to_message_out(db, m) for m in rows])


@router.delete("/messages/{message_id}", response_model=AdminActionResult)
def admin_delete_message(
    message_id: int,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    message = db.get(Message, message_id)
    if message is None:
        raise HTTPException(status_code=404, detail="留言不存在")
    message.status = "deleted"
    _log(db, admin, "delete_message", "message", message_id)
    db.commit()
    return AdminActionResult(success=True, detail="留言已删除")


@router.post("/comments/{comment_id}/block", response_model=AdminActionResult)
def block_comment(
    comment_id: int,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    comment = db.get(Comment, comment_id)
    if comment is None:
        raise HTTPException(status_code=404, detail="评论不存在")
    comment.status = "blocked"
    _log(db, admin, "block_comment", "comment", comment_id)
    db.commit()
    return AdminActionResult(success=True, detail="评论已屏蔽")


@router.post("/comments/{comment_id}/unblock", response_model=AdminActionResult)
def unblock_comment(
    comment_id: int,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    comment = db.get(Comment, comment_id)
    if comment is None:
        raise HTTPException(status_code=404, detail="评论不存在")
    comment.status = "normal"
    _log(db, admin, "unblock_comment", "comment", comment_id)
    db.commit()
    return AdminActionResult(success=True, detail="评论已取消屏蔽")


@router.post("/users/{user_id}/mute", response_model=AdminActionResult)
def mute_user(
    user_id: int,
    body: MuteRequest,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(status_code=404, detail="用户不存在")
    target.status = "muted"
    target.muted_until = body.muted_until
    _log(db, admin, "mute", "user", user_id)
    db.commit()
    return AdminActionResult(success=True, detail="用户已禁言")


@router.post("/users/{user_id}/unmute", response_model=AdminActionResult)
def unmute_user(
    user_id: int,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(status_code=404, detail="用户不存在")
    target.status = "normal"
    target.muted_until = None
    _log(db, admin, "unmute", "user", user_id)
    db.commit()
    return AdminActionResult(success=True, detail="用户已解禁")


@router.get("/comments", response_model=AdminCommentListOut)
def admin_list_comments(
    keyword: str = Query(default="", max_length=50),
    status: str = Query(default=""),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    query = select(Comment).order_by(Comment.created_at.desc())
    if keyword:
        query = query.where(Comment.content.like(f"%{keyword}%"))
    if status:
        query = query.where(Comment.status == status)
    total = db.execute(select(func.count()).select_from(query.subquery())).scalar()
    rows = db.execute(
        query.offset((page - 1) * page_size).limit(page_size)
    ).scalars()
    return AdminCommentListOut(total=total, items=[CommentOut.model_validate(c) for c in rows])


@router.get("/users", response_model=AdminUserListOut)
def admin_list_users(
    keyword: str = Query(default="", max_length=50),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    query = select(User).order_by(User.created_at.desc())
    if keyword:
        like = f"%{keyword}%"
        query = query.where(or_(User.nickname.like(like), User.openid.like(like)))
    total = db.execute(select(func.count()).select_from(query.subquery())).scalar()
    rows = db.execute(
        query.offset((page - 1) * page_size).limit(page_size)
    ).scalars()
    return AdminUserListOut(total=total, items=[UserOut.model_validate(u) for u in rows])
