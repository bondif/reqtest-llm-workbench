from app.main import app
from fastapi.testclient import TestClient

def test_get_docs_returns_200_with_swagger_html():
    client = TestClient(app)
    r = client.get('/docs')
    assert r.status_code == 200
    body = r.text
    assert 'swagger' in body.lower()
    assert 'SwaggerUIBundle' in body

test_get_docs_returns_200_with_swagger_html()

from app.main import app
from fastapi.testclient import TestClient

def test_post_docs_returns_405_method_not_allowed():
    client = TestClient(app, raise_server_exceptions=False)
    r = client.post('/docs')
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 500

test_post_docs_returns_405_method_not_allowed()

from app.main import app
from fastapi.testclient import TestClient

def test_get_docs_wrong_path_returns_404():
    client = TestClient(app, raise_server_exceptions=False)
    r = client.get('/doc')
    assert r.status_code == 404
    assert r.status_code != 200

test_get_docs_wrong_path_returns_404()

from app.main import app
from fastapi.testclient import TestClient

def test_get_docs_content_type_is_text_html():
    client = TestClient(app)
    r = client.get('/docs')
    assert r.status_code == 200
    ct = r.headers.get('content-type', '')
    assert ct.startswith('text/html')
    assert len(r.text) > 0

test_get_docs_content_type_is_text_html()

from app.main import app
from fastapi.testclient import TestClient

def test_get_docs_body_contains_openapi_json_reference():
    client = TestClient(app)
    r = client.get('/docs')
    assert r.status_code == 200
    body = r.text
    assert '/openapi.json' in body
    assert 'swagger-ui' in body.lower()

test_get_docs_body_contains_openapi_json_reference()

from app.main import app
from fastapi.testclient import TestClient

def test_get_docs_with_query_param_still_returns_200():
    client = TestClient(app)
    r = client.get('/docs?foo=bar')
    assert r.status_code == 200
    assert 'swagger' in r.text.lower()

test_get_docs_with_query_param_still_returns_200()