from main import app
from fastapi.testclient import TestClient

def test_openapi_json_returns_200_with_json_content_type():
    client = TestClient(app)
    r = client.get('/openapi.json')
    assert r.status_code == 200
    assert 'application/json' in r.headers['content-type']
from main import app
from fastapi.testclient import TestClient

def test_openapi_json_payload_contains_exact_app_metadata():
    client = TestClient(app)
    r = client.get('/openapi.json')
    assert r.status_code == 200
    body = r.json()
    assert body['info']['title'] == 'python-samples-fastapi-restful'
    assert body['info']['version'] == '1.0.0'
    assert body['openapi'].startswith('3.')
from main import app
from fastapi.testclient import TestClient

def test_openapi_json_post_method_returns_405():
    client = TestClient(app)
    r = client.post('/openapi.json')
    assert r.status_code == 405
from main import app
from fastapi.testclient import TestClient

def test_openapi_json_mandatory_top_level_keys_present_and_non_empty():
    client = TestClient(app)
    r = client.get('/openapi.json')
    assert r.status_code == 200
    body = r.json()
    assert 'openapi' in body
    assert isinstance(body['openapi'], str)
    assert len(body['openapi']) > 0
    assert 'info' in body
    assert isinstance(body['info'], dict)
    assert len(body['info']) > 0
    assert 'paths' in body
    assert isinstance(body['paths'], dict)
    assert len(body['paths']) > 0
from main import app
from fastapi.testclient import TestClient

def test_openapi_json_openapi_version_is_exactly_3x():
    client = TestClient(app)
    r = client.get('/openapi.json')
    assert r.status_code == 200
    body = r.json()
    ov = body['openapi']
    assert isinstance(ov, str)
    assert ov[0] == '3'
    assert ov[1] == '.'
    assert not ov.startswith('2.')
    assert not ov.startswith('4.')
from main import app
from fastapi.testclient import TestClient

def test_openapi_json_paths_includes_players_and_health_routes():
    client = TestClient(app)
    r = client.get('/openapi.json')
    assert r.status_code == 200
    body = r.json()
    paths = body['paths']
    player_paths = [k for k in paths if 'players' in k]
    health_paths = [k for k in paths if 'health' in k]
    assert len(player_paths) > 0
    assert len(health_paths) > 0
from main import app
from fastapi.testclient import TestClient

def test_openapi_json_wrong_path_returns_404():
    client = TestClient(app)
    r = client.get('/openapi.jsn')
    assert r.status_code == 404
