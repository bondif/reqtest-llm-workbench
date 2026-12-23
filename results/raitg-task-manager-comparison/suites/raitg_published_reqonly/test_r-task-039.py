from app.main import app
from fastapi.testclient import TestClient

def test_sixty_requests_all_succeed():
    client = TestClient(app)
    responses = [client.get("/tasks") for _ in range(60)]
    status_codes = [r.status_code for r in responses]
    for i, code in enumerate(status_codes):
        assert code == 200, f"Request {i+1}/60 returned {code}, expected 200"
    assert len(status_codes) == 60

test_sixty_requests_all_succeed()

from app.main import app
from fastapi.testclient import TestClient

def test_fifty_nine_requests_all_succeed():
    client = TestClient(app)
    responses = [client.get("/tasks") for _ in range(59)]
    status_codes = [r.status_code for r in responses]
    assert len(status_codes) == 59
    for i, code in enumerate(status_codes):
        assert code == 200, f"Request {i+1}/59 returned {code}, expected 200"
    non_ok = [c for c in status_codes if c != 200]
    assert non_ok == [], f"Unexpected non-200 codes: {non_ok}"

test_fifty_nine_requests_all_succeed()

from app.main import app
from fastapi.testclient import TestClient

def test_malformed_request_returns_4xx_not_rate_limit():
    client = TestClient(app, raise_server_exceptions=False)
    r = client.post("/tasks", json={})
    assert r.status_code == 422, f"Expected 422, got {r.status_code}"
    assert r.status_code != 429, "Should not be a rate-limit error"
    assert r.status_code != 200, "Should not succeed with empty body"
    body = r.json()
    assert "detail" in body, f"Expected 'detail' in error body, got {body}"

test_malformed_request_returns_4xx_not_rate_limit()

from app.main import app
from fastapi.testclient import TestClient

def test_sixty_first_request_still_succeeds():
    client = TestClient(app)
    responses = [client.get("/tasks") for _ in range(61)]
    status_codes = [r.status_code for r in responses]
    assert len(status_codes) == 61
    throttled = [i for i, c in enumerate(status_codes) if c == 429]
    assert throttled == [], f"Requests throttled at positions: {throttled}"
    for i, code in enumerate(status_codes):
        assert code == 200, f"Request {i+1}/61 returned {code}, expected 200"

test_sixty_first_request_still_succeeds()