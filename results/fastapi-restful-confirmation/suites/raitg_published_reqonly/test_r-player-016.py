from main import app
from fastapi.testclient import TestClient

def test_health_get_returns_200_and_status_ok():
    client = TestClient(app)
    r = client.get('/health/')
    assert r.status_code == 200
    body = r.json()
    assert body == {'status': 'ok'}
    assert list(body.keys()) == ['status']
    assert body['status'] == 'ok'
from main import app
from fastapi.testclient import TestClient

def test_health_post_returns_4xx():
    client = TestClient(app)
    r = client.post('/health/')
    assert r.status_code != 200
    assert 400 <= r.status_code <= 499
from main import app
from fastapi.testclient import TestClient

def test_health_response_body_exact_structure_boundary():
    client = TestClient(app)
    r = client.get('/health/')
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body, dict)
    assert len(body) == 1
    assert 'status' in body
    assert 'Status' not in body
    assert 'state' not in body
    val = body['status']
    assert val == 'ok'
    assert val != 'OK'
    assert val != 'okay'
    assert val != ''
    assert val is not None
from main import app
from fastapi.testclient import TestClient

def test_health_content_type_is_json():
    client = TestClient(app)
    r = client.get('/health/')
    assert r.status_code == 200
    content_type = r.headers.get('content-type', '')
    assert 'application/json' in content_type
from main import app
from fastapi.testclient import TestClient

def test_health_unknown_path_returns_404():
    client = TestClient(app)
    r = client.get('/health/extra')
    assert r.status_code == 404
    assert r.status_code != 200
