def test_dev_login_creates_admin(client):
    resp = client.post("/api/auth/dev-login", json={"openid": "boss", "role": "admin"})
    assert resp.status_code == 200
    assert resp.json()["access_token"]

    resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {resp.json()['access_token']}"})
    assert resp.status_code == 200
    assert resp.json()["role"] == "admin"
    assert resp.json()["openid"] == "boss"


def test_dev_login_requires_debug(client):
    import app.routers.auth as auth_router
    from app.config import settings

    original = settings.DEBUG
    settings.DEBUG = False
    try:
        resp = client.post("/api/auth/dev-login", json={"openid": "hacker", "role": "admin"})
        assert resp.status_code == 403
    finally:
        settings.DEBUG = original


def test_wxlogin_dev_mode(client):
    resp = client.post("/api/auth/wxlogin", json={"code": "mock_code_123"})
    assert resp.status_code == 200
    token = resp.json()["access_token"]
    resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["openid"] == "dev_mock_code_123"


def test_me_requires_auth(client):
    assert client.get("/api/auth/me").status_code == 401
