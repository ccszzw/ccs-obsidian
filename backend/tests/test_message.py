import pytest

MSG = {
    "title": "小区橘猫",
    "content": "小区门口有只橘猫受伤了",
    "longitude": 116.4005,
    "latitude": 39.9005,
    "address_text": "某小区门口",
    "media": [],
}


def test_create_requires_auth(client):
    assert client.post("/api/messages", json=MSG).status_code == 401


def test_create_and_get_message(client, user_headers):
    resp = client.post("/api/messages", headers=user_headers, json=MSG)
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "小区橘猫"
    assert data["ai_dup_status"] == "none"

    resp = client.get(f"/api/messages/{data['id']}", headers=user_headers)
    assert resp.status_code == 200
    assert resp.json()["id"] == data["id"]


def test_list_messages(client, user_headers):
    client.post("/api/messages", headers=user_headers, json=MSG)
    resp = client.get("/api/messages", headers=user_headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] >= 1
    assert body["items"]


def test_list_messages_by_location_returns_distance(client, user_headers):
    client.post("/api/messages", headers=user_headers, json=MSG)
    resp = client.get(
        "/api/messages",
        params={"lat": 39.9005, "lng": 116.4005, "radius": 5000},
        headers=user_headers,
    )
    items = resp.json()["items"]
    assert items
    assert items[0]["distance"] is not None


def test_delete_own_message(client, user_headers):
    m = client.post("/api/messages", headers=user_headers, json=MSG).json()
    resp = client.delete(f"/api/messages/{m['id']}", headers=user_headers)
    assert resp.status_code == 200
    assert resp.json()["deleted"] is True
    assert client.get(f"/api/messages/{m['id']}", headers=user_headers).status_code == 404


def test_cannot_delete_others_message(client, user_headers):
    m = client.post("/api/messages", headers=user_headers, json=MSG).json()
    other = client.post("/api/auth/dev-login", json={"openid": "user2", "role": "user"}).json()
    other_headers = {"Authorization": f"Bearer {other['access_token']}"}
    resp = client.delete(f"/api/messages/{m['id']}", headers=other_headers)
    assert resp.status_code == 403


def test_muted_user_cannot_create(client, user_headers, admin_headers):
    # 禁言 user1
    client.post("/api/admin/users/1/mute", headers=admin_headers, json={"user_id": 1})
    resp = client.post("/api/messages", headers=user_headers, json=MSG)
    assert resp.status_code == 403


def test_my_messages(client, user_headers):
    client.post("/api/messages", headers=user_headers, json=MSG)
    resp = client.get("/api/messages/my", headers=user_headers)
    assert resp.status_code == 200
    assert resp.json()["total"] >= 1


def test_idempotent_create_returns_same_message(client, user_headers):
    body = {**MSG, "client_msg_id": "req-001"}
    r1 = client.post("/api/messages", headers=user_headers, json=body)
    assert r1.status_code == 201
    r2 = client.post("/api/messages", headers=user_headers, json=body)
    assert r2.status_code == 200
    assert r1.json()["id"] == r2.json()["id"]

    resp = client.get("/api/messages/my", headers=user_headers)
    assert resp.json()["total"] == 1


def test_idempotent_key_unique_per_user(client, user_headers):
    r1 = client.post("/api/messages", headers=user_headers, json={**MSG, "client_msg_id": "req-002"})
    other = client.post("/api/auth/dev-login", json={"openid": "user3", "role": "user"}).json()
    other_headers = {"Authorization": f"Bearer {other['access_token']}"}
    r2 = client.post("/api/messages", headers=other_headers, json={**MSG, "client_msg_id": "req-002"})
    assert r2.status_code == 201
    assert r1.json()["id"] != r2.json()["id"]
