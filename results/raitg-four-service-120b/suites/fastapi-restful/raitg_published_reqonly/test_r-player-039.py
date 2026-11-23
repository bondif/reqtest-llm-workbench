from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_health_get_returns_200():
    r = client.get('/health/')
    assert r.status_code == 200


from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_health_post_returns_405():
    r = client.post('/health/')
    assert r.status_code == 405
    assert r.status_code != 200


import time
from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_health_response_time_under_one_second():
    start = time.monotonic()
    r = client.get('/health/')
    elapsed_ms = (time.monotonic() - start) * 1000
    assert r.status_code == 200
    assert elapsed_ms < 1000, f'Latency {elapsed_ms:.1f}ms >= 1000ms boundary'


from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_health_response_body_is_valid_json_with_status_key():
    r = client.get('/health/')
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body, dict), f'Expected dict, got {type(body)}'
    assert len(body) > 0, 'Response body must not be empty dict'
    values = list(body.values())
    assert any(
        isinstance(v, str) and v.lower() in ('ok', 'healthy', 'up', 'alive')
        for v in values
    ), f'No healthy-status value found in {body}'


from main import app
from fastapi.testclient import TestClient

client = TestClient(app, raise_server_exceptions=False)

def test_wrong_path_returns_404():
    r = client.get('/healthz', follow_redirects=False)
    assert r.status_code == 404
    assert r.status_code != 200
