from fastapi.testclient import TestClient
from app.main import app

def test_unicode_title_roundtrip_positive():
    client = TestClient(app)
    unicode_title = "\u4e2d\u6587 \u0639\u0631\u0628\u064a \U0001f600 \u041f\u0440\u0438\u0432\u0435\u0442"
    payload = {"title": unicode_title, "description": None, "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == unicode_title
    assert body["completed"] == False
    assert isinstance(body["id"], int)


from fastapi.testclient import TestClient
from app.main import app

def test_unicode_title_exceeds_max_length_rejected():
    client = TestClient(app)
    # 101 CJK characters – each is a single Unicode code point
    long_title = "\u4e2d" * 101
    assert len(long_title) == 101
    payload = {"title": long_title, "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body


from fastapi.testclient import TestClient
from app.main import app

def test_unicode_title_exactly_100_chars_accepted():
    client = TestClient(app)
    # 50 CJK + 50 Cyrillic = 100 code points
    title_100 = "\u4e2d" * 50 + "\u041f" * 50
    assert len(title_100) == 100
    payload = {"title": title_100, "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == title_100
    assert len(body["title"]) == 100
    assert body["completed"] == False


from fastapi.testclient import TestClient
from app.main import app

def test_unicode_title_exactly_1_char_accepted():
    client = TestClient(app)
    single_char = "\U0001f600"  # emoji, 1 Unicode code point
    assert len(single_char) == 1
    payload = {"title": single_char, "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == single_char
    assert len(body["title"]) == 1
    assert isinstance(body["id"], int)


from fastapi.testclient import TestClient
from app.main import app

def test_unicode_title_empty_string_rejected():
    client = TestClient(app)
    payload = {"title": "", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)


from fastapi.testclient import TestClient
from app.main import app

def test_unicode_title_mixed_ascii_unicode_roundtrip():
    client = TestClient(app)
    mixed_title = "Task: \u4e2d\u6587 & caf\u00e9 \u03b1\u03b2\u03b3"
    payload = {"title": mixed_title, "description": "desc with \u00e9\u00e0", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == mixed_title
    assert body["description"] == "desc with \u00e9\u00e0"
    assert body["completed"] == False
    assert isinstance(body["id"], int)
