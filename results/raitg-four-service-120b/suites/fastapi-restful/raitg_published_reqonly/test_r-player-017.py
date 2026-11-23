from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_openapi_json_get_returns_200_with_valid_schema():
    r = client.get('/openapi.json')
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body, dict)
    assert 'openapi' in body
    openapi_version = body['openapi']
    assert isinstance(openapi_version, str)
    assert openapi_version.startswith('3.')
    assert not openapi_version.startswith('2.')
    assert not openapi_version.startswith('4.')
    assert 'info' in body
    assert 'paths' in body
    assert isinstance(body['paths'], dict)


from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_openapi_json_post_returns_405_method_not_allowed():
    r = client.post('/openapi.json', json={})
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 500


from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_openapi_json_content_type_and_version_boundary():
    r = client.get('/openapi.json')
    assert r.status_code == 200
    content_type = r.headers.get('content-type', '')
    assert 'application/json' in content_type
    body = r.json()
    openapi_version = body.get('openapi', '')
    assert '.' in openapi_version
    major_str = openapi_version.split('.')[0]
    major = int(major_str)
    assert major == 3
    assert major != 2
    assert major != 4
    raw = r.content
    assert len(raw) > 0
