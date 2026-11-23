from main import app
from fastapi.testclient import TestClient

def test_get_docs_returns_200_with_swagger_html():
    client = TestClient(app)
    response = client.get('/docs')
    assert response.status_code == 200
    body = response.text
    assert len(body) > 0
    assert 'swagger' in body.lower()
from main import app
from fastapi.testclient import TestClient

def test_get_docs_content_type_is_html():
    client = TestClient(app)
    response = client.get('/docs')
    assert response.status_code == 200
    content_type = response.headers.get('content-type', '')
    assert 'text/html' in content_type
from main import app
from fastapi.testclient import TestClient

def test_get_docs_body_contains_app_title():
    client = TestClient(app)
    response = client.get('/docs')
    assert response.status_code == 200
    assert 'python-samples-fastapi-restful' in response.text
from main import app
from fastapi.testclient import TestClient

def test_post_docs_returns_405_method_not_allowed():
    client = TestClient(app)
    response = client.post('/docs')
    assert response.status_code == 405
    assert response.status_code != 200
from main import app
from fastapi.testclient import TestClient

def test_get_docs_status_code_exact_boundary():
    client = TestClient(app)
    response = client.get('/docs')
    assert response.status_code == 200
    assert response.status_code != 199
    assert response.status_code != 201
    assert response.status_code != 204
from main import app
from fastapi.testclient import TestClient

def test_get_nonexistent_path_returns_404_not_docs():
    client = TestClient(app)
    response = client.get('/docz')
    assert response.status_code == 404
    assert response.status_code != 200
from main import app
from fastapi.testclient import TestClient

def test_get_docs_response_body_contains_openapi_marker():
    client = TestClient(app)
    response = client.get('/docs')
    assert response.status_code == 200
    assert 'openapi' in response.text.lower()
