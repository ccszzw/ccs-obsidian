def test_upload_rejects_wrong_type(client, user_headers):
    resp = client.post(
        "/api/upload",
        headers=user_headers,
        files={"file": ("a.txt", b"hello", "text/plain")},
    )
    assert resp.status_code == 400


def test_upload_image_ok(client, user_headers):
    resp = client.post(
        "/api/upload",
        headers=user_headers,
        files={"file": ("a.jpg", b"\xff\xd8\xff" + b"0" * 64, "image/jpeg")},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["media_type"] == "image"
    assert data["url"].endswith(".jpg")
    assert "/uploads/" in data["url"]


def test_upload_video_ok(client, user_headers):
    resp = client.post(
        "/api/upload",
        headers=user_headers,
        files={"file": ("v.mp4", b"\x00\x00\x00\x18ftypmp42", "video/mp4")},
    )
    assert resp.status_code == 200
    assert resp.json()["media_type"] == "video"
