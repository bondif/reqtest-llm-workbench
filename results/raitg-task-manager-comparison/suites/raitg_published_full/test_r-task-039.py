from app.main import app
from fastapi.testclient import TestClient

def test_sixty_requests_all_return_200():
    client = TestClient(app)
    responses = [client.get("/tasks/") for _ in range(60)]
    status_codes = [r.status_code for r in responses]
    assert len(status_codes) == 60
    for i, code in enumerate(status_codes):
        assert code == 200, f"Request {i+1} returned {code}, expected 200"
    assert status_codes.count(200) == 60
    assert 429 not in status_codes

test_sixty_requests_all_return_200()

from app.main import app
from fastapi.testclient import TestClient

def test_boundary_60th_request_returns_200_not_429():
    client = TestClient(app)
    for i in range(59):
        r = client.get("/tasks/")
        assert r.status_code == 200, f"Request {i+1} failed with {r.status_code}"
    r_60 = client.get("/tasks/")
    assert r_60.status_code == 200
    assert r_60.status_code != 429
    assert r_60.status_code != 503
    body = r_60.json()
    assert isinstance(body, list)

test_boundary_60th_request_returns_200_not_429()

from app.main import app
from fastapi.testclient import TestClient

def test_malformed_request_returns_4xx_not_rate_limit():
    client = TestClient(app)
    r = client.post("/tasks/", json={})
    assert r.status_code == 422
    assert r.status_code != 429
    assert r.status_code != 200
    body = r.json()
    assert "detail" in body

test_malformed_request_returns_4xx_not_rate_limit()

from app.main import app
from fastapi.testclient import TestClient

def test_59_requests_below_threshold_all_succeed():
    client = TestClient(app)
    codes = [client.get("/tasks/").status_code for _ in range(59)]
    assert len(codes) == 59
    assert all(c == 200 for c in codes)
    assert codes.count(200) == 59
    assert 429 not in codes
    assert 503 not in codes

test_59_requests_below_threshold_all_succeed()

from app.main import app
from fastapi.testclient import TestClient
import json

def test_rate_limit_not_triggered_response_body_consistent():
    client = TestClient(app)
    for i in range(60):
        r = client.get("/tasks/")
        assert r.status_code == 200, f"Request {i+1}: got {r.status_code}"
        body = r.json()
        assert isinstance(body, list), f"Request {i+1}: body is not a list: {body}"
        raw = r.text.lower()
        assert "rate limit" not in raw
        assert "too many" not in raw

test_rate_limit_not_triggered_response_body_consistent()

from app.main import app
from fastapi.testclient import TestClient

def test_create_task_60_times_no_throttle():
    client = TestClient(app)
    for i in range(60):
        payload = {"title": f"Task {i}", "description": "perf test", "completed": False}
        r = client.post("/tasks/", json=payload)
        assert r.status_code == 201, f"Request {i+1}: got {r.status_code}"
        body = r.json()
        assert "id" in body
        assert isinstance(body["id"], int)
        assert body["title"] == f"Task {i}"
        assert r.status_code != 429

test_create_task_60_times_no_throttle()