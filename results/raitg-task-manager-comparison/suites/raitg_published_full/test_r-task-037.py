from fastapi.testclient import TestClient
from app.main import app

def test_title_leading_and_trailing_whitespace_trimmed():
    client = TestClient(app)
    payload = {"title": "  Buy milk  ", "description": None, "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "Buy milk"
    assert body["title"] != "  Buy milk  "
    assert body["title"] != "Buy milk "
    assert body["title"] != " Buy milk"


from fastapi.testclient import TestClient
from app.main import app

def test_title_leading_whitespace_only_trimmed():
    client = TestClient(app)
    payload = {"title": "   Walk dog", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "Walk dog"
    assert body["title"] != "   Walk dog"


from fastapi.testclient import TestClient
from app.main import app

def test_title_trailing_whitespace_only_trimmed():
    client = TestClient(app)
    payload = {"title": "Read book   ", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "Read book"
    assert body["title"] != "Read book   "


from fastapi.testclient import TestClient
from app.main import app

def test_title_all_whitespace_rejected():
    client = TestClient(app)
    payload = {"title": "     ", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422
    assert r.status_code != 201
    assert r.status_code != 200


from fastapi.testclient import TestClient
from app.main import app

def test_title_single_space_rejected_as_boundary():
    client = TestClient(app)
    # Single space trims to empty string: length 0 < min_length 1
    payload = {"title": " ", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422
    assert r.status_code != 201
    # Confirm a single non-space char (length 1 after trim) IS accepted
    payload_ok = {"title": " a ", "completed": False}
    r2 = client.post("/tasks/", json=payload_ok)
    assert r2.status_code == 201
    assert r2.json()["title"] == "a"


from fastapi.testclient import TestClient
from app.main import app

def test_title_internal_spaces_preserved():
    client = TestClient(app)
    payload = {"title": "Buy fresh milk", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "Buy fresh milk"
    assert body["title"] != "Buyfreshmilk"
    assert body["title"] != "Buy  fresh  milk"


from fastapi.testclient import TestClient
from app.main import app

def test_title_tab_and_newline_trimmed():
    client = TestClient(app)
    payload = {"title": "\tClean house\n", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "Clean house"
    assert body["title"] != "\tClean house\n"
    assert body["title"] != "Clean house\n"
    assert body["title"] != "\tClean house"


from fastapi.testclient import TestClient
from app.main import app

def test_title_no_whitespace_unchanged():
    client = TestClient(app)
    payload = {"title": "Exercise", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "Exercise"
    assert isinstance(body["id"], int)
    assert body["completed"] == False
