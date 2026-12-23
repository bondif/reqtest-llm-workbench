from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_limit_within_valid_range_returns_200():
    r = client.get("/tasks/?limit=10")
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body, list)

from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_limit_far_above_cap_returns_422():
    r = client.get("/tasks/?limit=9999")
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)
    assert len(body["detail"]) >= 1

from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_limit_at_exact_cap_returns_200():
    r = client.get("/tasks/?limit=100")
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body, list)

from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_limit_one_above_cap_returns_422():
    r = client.get("/tasks/?limit=101")
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    details = body["detail"]
    assert isinstance(details, list)
    assert len(details) >= 1
    locs = [str(d.get("loc", "")) for d in details]
    assert any("limit" in loc for loc in locs)

from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_limit_one_below_cap_returns_200():
    r = client.get("/tasks/?limit=99")
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body, list)

from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_limit_zero_returns_200_empty_list():
    r = client.get("/tasks/?limit=0")
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body, list)
    assert body == []

from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_limit_negative_returns_422():
    r = client.get("/tasks/?limit=-1")
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)
    assert len(body["detail"]) >= 1