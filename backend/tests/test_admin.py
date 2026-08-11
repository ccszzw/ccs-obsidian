MSG = {
    "title": "小区橘猫",
    "content": "橘猫受伤",
    "longitude": 116.4005,
    "latitude": 39.9005,
    "media": [],
}


def _make_message(client, user_headers):
    return client.post("/api/messages", headers=user_headers, json=MSG).json()


def test_admin_requires_admin_role(client, user_headers):
    assert client.get("/api/admin/users", headers=user_headers).status_code == 403
    assert client.get("/api/admin/users").status_code == 401


def test_admin_list_users(client, admin_headers):
    resp = client.get("/api/admin/users", headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["total"] >= 1


def test_admin_list_messages(client, admin_headers, user_headers):
    _make_message(client, user_headers)
    resp = client.get("/api/admin/messages", headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["total"] >= 1


def test_admin_search_messages(client, admin_headers, user_headers):
    _make_message(client, user_headers)
    resp = client.get("/api/admin/messages", params={"keyword": "橘猫"}, headers=admin_headers)
    assert resp.json()["total"] >= 1
    resp = client.get("/api/admin/messages", params={"keyword": "不存在关键词"}, headers=admin_headers)
    assert resp.json()["total"] == 0


def test_merge_messages(client, admin_headers, user_headers):
    m1 = _make_message(client, user_headers)
    m2 = _make_message(client, user_headers)
    resp = client.post(
        "/api/admin/merge",
        headers=admin_headers,
        json={"primary_message_id": m1["id"], "merged_message_id": m2["id"]},
    )
    assert resp.status_code == 200
    assert resp.json()["merged"] is True
    # 合并后被合并留言不可见且挂靠主留言
    assert client.get(f"/api/messages/{m2['id']}", headers=user_headers).json()["status"] == "merged"
    assert (
        client.get(f"/api/messages/{m2['id']}", headers=user_headers).json()["merged_into_id"]
        == m1["id"]
    )


def test_merge_self_rejected(client, admin_headers, user_headers):
    m1 = _make_message(client, user_headers)
    resp = client.post(
        "/api/admin/merge",
        headers=admin_headers,
        json={"primary_message_id": m1["id"], "merged_message_id": m1["id"]},
    )
    assert resp.status_code == 400


def test_admin_delete_message(client, admin_headers, user_headers):
    m = _make_message(client, user_headers)
    resp = client.delete(f"/api/admin/messages/{m['id']}", headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["success"] is True


def test_block_unblock_comment(client, admin_headers, user_headers):
    m = _make_message(client, user_headers)
    c = client.post(f"/api/messages/{m['id']}/comments", headers=user_headers, json={"content": "恶评"}).json()

    resp = client.post(f"/api/admin/comments/{c['id']}/block", headers=admin_headers)
    assert resp.status_code == 200
    blocked = client.get("/api/admin/comments", params={"status": "blocked"}, headers=admin_headers)
    assert blocked.json()["total"] >= 1

    resp = client.post(f"/api/admin/comments/{c['id']}/unblock", headers=admin_headers)
    assert resp.status_code == 200
    normal = client.get("/api/admin/comments", params={"status": "normal"}, headers=admin_headers)
    assert normal.json()["total"] >= 1


def test_mute_and_unmute(client, admin_headers):
    resp = client.post("/api/admin/users/1/mute", headers=admin_headers, json={"user_id": 1})
    assert resp.status_code == 200
    users = client.get("/api/admin/users", headers=admin_headers).json()["items"]
    assert next(u for u in users if u["id"] == 1)["status"] == "muted"

    resp = client.post("/api/admin/users/1/unmute", headers=admin_headers)
    assert resp.status_code == 200
    users = client.get("/api/admin/users", headers=admin_headers).json()["items"]
    assert next(u for u in users if u["id"] == 1)["status"] == "normal"
