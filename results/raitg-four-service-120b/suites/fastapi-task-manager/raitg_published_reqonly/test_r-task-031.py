from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_unicode_title_multiscript_roundtrip():
    title = "\u4e2d\u6587\U0001F600\u0645\u0631\u062d\u0628\u0627"
    payload = {"title": title}
    r = client.post("/tasks/", json=payload)
    assert r.status_code in (200, 201), f"Expected 200 or 201, got {r.status_code}"
    body = r.json()
    assert "title" in body, f"'title' key missing from response: {body}"
    assert body["title"] == title, (
        f"Title not returned intact. Expected {title!r}, got {body['title']!r}"
    )


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_non_string_title_rejected():
    payload = {"title": 42}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422, (
        f"Expected 422 for non-string title, got {r.status_code}"
    )
    assert r.status_code != 200, "Non-string title must not return 200"
    assert r.status_code != 201, "Non-string title must not return 201"


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_single_unicode_codepoint_title_boundary():
    title = "\u00e9"
    assert len(title) == 1, "Precondition: title must be exactly 1 character"
    payload = {"title": title}
    r = client.post("/tasks/", json=payload)
    assert r.status_code in (200, 201), (
        f"Expected 200 or 201 for single-char Unicode title, got {r.status_code}"
    )
    body = r.json()
    assert "title" in body, f"'title' key missing from response: {body}"
    assert body["title"] == title, (
        f"Single Unicode char not returned intact. Expected {title!r}, got {body['title']!r}"
    )
    assert body["title"] != "", "Returned title must not be empty string"
    assert len(body["title"]) == 1, (
        f"Returned title length must be 1, got {len(body['title'])}"
    )
