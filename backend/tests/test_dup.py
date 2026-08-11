import pytest

from app.database import SessionLocal
from app.models import DuplicateRecord, Message, MessageMedia, User
from app.services.dup_detection import (
    compute_total_score,
    find_candidates,
    text_similarity,
    run_duplicate_detection,
)


@pytest.fixture
def two_nearby_messages(db):
    u = User(openid="dup_user", nickname="测试")
    db.add(u)
    db.flush()
    m1 = Message(
        user_id=u.id, title="救助橘猫", content="小区门口有只橘猫受伤了",
        longitude=116.4000, latitude=39.9000,
    )
    m2 = Message(
        user_id=u.id, title="发现橘猫", content="小区门口发现受伤橘猫一只",
        longitude=116.4005, latitude=39.9005,
    )
    db.add_all([m1, m2])
    db.flush()
    db.add(MessageMedia(message_id=m1.id, media_type="image", url="http://a/1.jpg"))
    db.commit()
    for m in (m1, m2):
        db.refresh(m)
    return m1, m2


def test_text_similarity():
    assert text_similarity("", "") == 0.0
    assert text_similarity("abc", "abc") > 0.9
    assert text_similarity("abc", "xyz") < 0.5


def test_find_candidates_filters_by_distance(db, two_nearby_messages):
    m1, m2 = two_nearby_messages
    far = Message(
        user_id=m1.user_id, title="远处", content="其他",
        longitude=120.0, latitude=30.0,
    )
    db.add(far)
    db.commit()
    candidates = find_candidates(db, m2)
    ids = {t.id for t, _, _ in candidates}
    assert m1.id in ids
    assert far.id not in ids


def test_compute_total_score():
    total = compute_total_score(0.5, 0.9, 0.8)
    # 0.3*0.5 + 0.5*0.9 + 0.2*0.8 = 0.76
    assert abs(total - 0.76) < 1e-9


@pytest.mark.asyncio
async def test_run_duplicate_detection_with_ai(db, two_nearby_messages, monkeypatch):
    from app.services import ai_client as ai_module

    async def fake_compare(text_a, text_b, urls_a, urls_b):
        return 0.95, "均为橘猫"

    monkeypatch.setattr(ai_module.ai_client, "api_key", "k")
    monkeypatch.setattr(ai_module.ai_client, "base_url", "http://fake")
    monkeypatch.setattr(ai_module.ai_client, "model", "m")
    monkeypatch.setattr(ai_module.ai_client, "compare", fake_compare)

    m1, m2 = two_nearby_messages
    await run_duplicate_detection(db, m2)
    db.refresh(m2)
    assert m2.ai_dup_status == "pending"
    records = db.query(DuplicateRecord).all()
    assert len(records) == 1
    assert records[0].source_message_id == m2.id
    assert records[0].target_message_id == m1.id
    assert records[0].image_score == 0.95


@pytest.mark.asyncio
async def test_run_duplicate_detection_without_ai(db, two_nearby_messages):
    m1, m2 = two_nearby_messages
    await run_duplicate_detection(db, m2)
    db.refresh(m2)
    assert m2.ai_dup_status in ("not_duplicate", "pending")
