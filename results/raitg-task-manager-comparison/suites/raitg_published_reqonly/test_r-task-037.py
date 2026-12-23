from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_title_with_leading_and_trailing_spaces_is_trimmed():
    payload = {"title": "   Buy milk   "}
    r = client.post("/tasks/", json=payload)
    assert r.status_code in (200, 201)
    body = r.json()
    assert body["title"] == "Buy milk"
    assert body["title"] != "   Buy milk   "
    assert not body["title"].startswith(" ")
    assert not body["title"].endswith(" ")


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_whitespace_only_title_is_rejected():
    payload = {"title": "     "}
    r = client.post("/tasks/", json=payload)
    assert r.status_code >= 400
    assert r.status_code < 500


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_title_with_single_leading_and_trailing_space_is_trimmed():
    payload = {"title": " A "}
    r = client.post("/tasks/", json=payload)
    assert r.status_code in (200, 201)
    body = r.json()
    assert body["title"] == "A"
    assert len(body["title"]) == 1
    assert body["title"] != " A "
    assert body["title"] != " A"
    assert body["title"] != "A "


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_title_with_tabs_and_newlines_is_trimmed():
    raw = "\t\nCall dentist\n\t"
    payload = {"title": raw}
    r = client.post("/tasks/", json=payload)
    assert r.status_code in (200, 201)
    body = r.json()
    assert body["title"] == "Call dentist"
    assert body["title"] != raw
    assert "\t" not in body["title"]
    assert "\n" not in body["title"]


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_title_without_whitespace_is_stored_unchanged():
    payload = {"title": "CleanTitle"}
    r = client.post("/tasks/", json=payload)
    assert r.status_code in (200, 201)
    body = r.json()
    assert body["title"] == "CleanTitle"
    assert body["title"] != "CleanTitl"
    assert body["title"] != "leanTitle"
    assert len(body["title"]) == 10
