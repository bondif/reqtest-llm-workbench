from fastapi.testclient import TestClient
from app.main import app

def test_limit_within_valid_range_returns_200():
    client = TestClient(app)
    r = client.get("/tasks/?limit=500")
    assert r.status_code == 200
    assert isinstance(r.json(), list)

test_limit_within_valid_range_returns_200()

from fastapi.testclient import TestClient
from app.main import app

def test_limit_far_above_cap_returns_422():
    client = TestClient(app)
    r = client.get("/tasks/?limit=9999")
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body

test_limit_far_above_cap_returns_422()

from fastapi.testclient import TestClient
from app.main import app

def test_limit_at_exact_cap_1000_returns_200():
    client = TestClient(app)
    r = client.get("/tasks/?limit=1000")
    assert r.status_code == 200
    assert isinstance(r.json(), list)

test_limit_at_exact_cap_1000_returns_200()

from fastapi.testclient import TestClient
from app.main import app

def test_limit_one_above_cap_1001_returns_422():
    client = TestClient(app)
    r = client.get("/tasks/?limit=1001")
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)

test_limit_one_above_cap_1001_returns_422()

from fastapi.testclient import TestClient
from app.main import app

def test_limit_one_below_cap_999_returns_200():
    client = TestClient(app)
    r = client.get("/tasks/?limit=999")
    assert r.status_code == 200
    assert isinstance(r.json(), list)

test_limit_one_below_cap_999_returns_200()

from fastapi.testclient import TestClient
from app.main import app

def test_limit_zero_returns_422():
    client = TestClient(app)
    r = client.get("/tasks/?limit=0")
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)

test_limit_zero_returns_422()

from fastapi.testclient import TestClient
from app.main import app

def test_limit_at_minimum_1_returns_200():
    client = TestClient(app)
    r = client.get("/tasks/?limit=1")
    assert r.status_code == 200
    assert isinstance(r.json(), list)

test_limit_at_minimum_1_returns_200()

from fastapi.testclient import TestClient
from app.main import app

def test_limit_422_response_structure():
    client = TestClient(app)
    r = client.get("/tasks/?limit=1001")
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    details = body["detail"]
    assert len(details) >= 1
    first = details[0]
    assert "loc" in first
    assert "msg" in first
    assert "type" in first
    assert "limit" in first["loc"] or "limit" in str(first["loc"])

test_limit_422_response_structure()