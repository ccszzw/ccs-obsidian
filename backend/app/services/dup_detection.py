import difflib

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models.message import Message, MessageMedia
from app.utils.geo import haversine_distance


def text_similarity(a: str, b: str) -> float:
    """基于字符级序列比对计算文本相似度 [0,1]。"""
    if not a or not b:
        return 0.0
    return difflib.SequenceMatcher(None, a, b).ratio()


def _location_score(distance_meters: float) -> float:
    """定位相似度:距离越近得分越高,超过阈值记为 0。"""
    threshold = settings.DUP_LOCATION_THRESHOLD_METERS
    if threshold <= 0:
        return 0.0
    return max(0.0, 1.0 - distance_meters / threshold)


def _media_urls(db: Session, message_id: int) -> list[str]:
    rows = db.execute(
        select(MessageMedia).where(MessageMedia.message_id == message_id)
    ).scalars()
    return [m.url for m in rows]


def compute_total_score(text_score: float, image_score: float, location_score: float) -> float:
    """定位、图片、文本三路加权综合。图片相似度为空(未配置 AI)时按 0 处理。"""
    return (
        text_score * settings.DUP_TEXT_SCORE_WEIGHT
        + (image_score or 0.0) * settings.DUP_IMAGE_SCORE_WEIGHT
        + location_score * settings.DUP_LOCATION_SCORE_WEIGHT
    )


def find_candidates(db: Session, message: Message) -> list[tuple[Message, float, float]]:
    """按定位阈值筛选候选留言,返回 [(目标留言, 文本相似度, 定位相似度)]。"""
    active = db.execute(
        select(Message).where(
            Message.status == "active",
            Message.id != message.id,
            Message.ai_dup_status != "duplicate",  # 已确认重复的不再参与
        )
    ).scalars()

    candidates: list[tuple[Message, float, float]] = []
    for target in active:
        distance = haversine_distance(
            message.latitude, message.longitude, target.latitude, target.longitude
        )
        if distance > settings.DUP_LOCATION_THRESHOLD_METERS:
            continue
        candidates.append(
            (
                target,
                text_similarity(message.content, target.content),
                _location_score(distance),
            )
        )
    return candidates


async def run_duplicate_detection(db: Session, message: Message) -> None:
    """对新留言执行重复检测,图文比对调用多模态模型,结果写入 duplicate_records。

    未配置 AI 模型时退化为"文本相似度 + 定位"的本地判断,保证流程可跑通。
    """
    from app.models.duplicate import DuplicateRecord
    from app.services.ai_client import ai_client

    candidates = find_candidates(db, message)
    source_urls = _media_urls(db, message.id)
    records: list[DuplicateRecord] = []

    for target, text_score, location_score in candidates:
        image_score: float | None = None
        reason = ""
        if ai_client.enabled and (source_urls or _media_urls(db, target.id)):
            try:
                image_score, reason = await ai_client.compare(
                    message.content,
                    target.content,
                    source_urls,
                    _media_urls(db, target.id),
                )
            except Exception:
                # AI 调用失败不阻断流程,记录后继续
                image_score = None
                reason = "AI 比对失败"

        total = compute_total_score(text_score, image_score, location_score)
        if total < settings.DUP_TOTAL_THRESHOLD:
            continue

        distance = haversine_distance(
            message.latitude, message.longitude, target.latitude, target.longitude
        )
        records.append(
            DuplicateRecord(
                source_message_id=message.id,
                target_message_id=target.id,
                text_score=text_score,
                image_score=image_score or 0.0,
                location_distance=distance,
                total_score=total,
                ai_reason=reason or None,
            )
        )

    if records:
        db.add_all(records)
        message.ai_dup_status = "pending"  # 待管理员审核
    else:
        message.ai_dup_status = "not_duplicate"
    db.commit()


async def run_duplicate_detection_background(message_id: int) -> None:
    """供后台任务调用:自建会话执行检测,避免使用已关闭的请求会话。"""
    from app.database import SessionLocal

    db = SessionLocal()
    try:
        message = db.get(Message, message_id)
        if message is not None and message.status == "active":
            await run_duplicate_detection(db, message)
    finally:
        db.close()
