MSG = {
    "title": "小区橘猫",
    "content": "橘猫受伤",
    "longitude": 116.4005,
    "latitude": 39.9005,
    "media": [],
}


def _make_message(client, user_headers):
    return client.post("/api/messages", headers=user_headers, json=MSG).json()


def test_add_comment(client, user_headers):
    m = _make_message(client, user_headers)
    resp = client.post(
        f"/api/messages/{m['id']}/comments",
        headers=user_headers,
        json={"content": "我来帮忙"},
    )
    assert resp.status_code == 201
    assert resp.json()["content"] == "我来帮忙"


def test_list_comments(client, user_headers):
    m = _make_message(client, user_headers)
    client.post(f"/api/messages/{m['id']}/comments", headers=user_headers, json={"content": "你好"})
    resp = client.get(f"/api/messages/{m['id']}/comments", headers=user_headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 1


def test_comment_empty_rejected(client, user_headers):
    m = _make_message(client, user_headers)
    resp = client.post(f"/api/messages/{m['id']}/comments", headers=user_headers, json={"content": ""})
    assert resp.status_code == 422


def test_muted_user_cannot_comment(client, user_headers, admin_headers):
    m = _make_message(client, user_headers)
    client.post("/api/admin/users/1/mute", headers=admin_headers, json={"user_id": 1})
    resp = client.post(
        f"/api/messages/{m['id']}/comments", headers=user_headers, json={"content": "x"}
    )
    assert resp.status_code == 403
