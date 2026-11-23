from app.main import app
from fastapi.testclient import TestClient

def test_root_get_returns_200_with_welcome_payload():
    client = TestClient(app)
    r = client.get('/')
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body, dict)
    assert len(body) > 0
    values = list(body.values())
    assert any((isinstance(v, str) and len(v) > 0 for v in values))
from app.main import app
from fastapi.testclient import TestClient

def test_root_post_returns_405_method_not_allowed():
    client = TestClient(app, raise_server_exceptions=False)
    r = client.post('/', json={})
    assert r.status_code != 200
    assert r.status_code == 405
from app.main import app
from fastapi.testclient import TestClient

def test_root_response_content_type_is_json():
    client = TestClient(app)
    r = client.get('/')
    assert r.status_code == 200
    ct = r.headers.get('content-type', '')
    assert 'application/json' in ct
    assert len(r.content) > 0
    body = r.json()
    assert isinstance(body, dict)
from app.main import app
from fastapi.testclient import TestClient

def test_wrong_path_returns_404_not_200():
    client = TestClient(app, raise_server_exceptions=False)
    r = client.get('/nonexistent-endpoint-xyz')
    assert r.status_code != 200
    assert r.status_code == 404
from app.main import app
from fastapi.testclient import TestClient

def test_root_get_exact_status_not_201_or_204():
    client = TestClient(app)
    r = client.get('/')
    assert r.status_code == 200
    assert r.status_code != 201
    assert r.status_code != 204
    assert r.status_code != 199
    assert r.status_code != 500
