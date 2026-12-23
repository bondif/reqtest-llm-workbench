from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_get_docs_returns_200_with_swagger_html():
    r = client.get('/docs')
    assert r.status_code == 200
    body = r.text
    assert 'swagger' in body.lower()
    assert 'SwaggerUIBundle' in body


from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_post_docs_returns_405_method_not_allowed():
    r = client.post('/docs')
    assert r.status_code == 405
    assert r.status_code != 200


from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_get_docs_content_type_is_html_and_body_nonempty():
    r = client.get('/docs')
    assert r.status_code == 200
    content_type = r.headers.get('content-type', '')
    assert content_type.startswith('text/html')
    body_bytes = r.content
    assert len(body_bytes) > 0
    assert 'openapi' in r.text.lower()
