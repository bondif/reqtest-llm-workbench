from main import app
from fastapi.testclient import TestClient

def test_health_returns_200_ok():
    client = TestClient(app)
    response = client.get('/health/')
    assert response.status_code == 200
    body = response.json()
    assert body == {'status': 'ok'}
    assert 'application/json' in response.headers['content-type']
from main import app
from fastapi.testclient import TestClient

def test_health_status_field_exact_value():
    client = TestClient(app)
    response = client.get('/health/')
    assert response.status_code == 200
    body = response.json()
    assert isinstance(body, dict)
    assert len(body) == 1
    assert 'status' in body
    assert body['status'] == 'ok'
    assert body['status'] != 'OK'
    assert body['status'] != 'okay'
    assert body['status'] != 'up'
from main import app
from fastapi.testclient import TestClient

def test_health_post_method_not_allowed():
    client = TestClient(app)
    response = client.post('/health/')
    assert response.status_code != 200
    assert response.status_code == 405
from main import app
from fastapi.testclient import TestClient

def test_health_put_method_not_allowed():
    client = TestClient(app)
    response = client.put('/health/')
    assert response.status_code != 200
    assert response.status_code == 405
from main import app
from fastapi.testclient import TestClient

def test_health_response_is_not_4xx_or_5xx():
    client = TestClient(app)
    response = client.get('/health/')
    assert response.status_code == 200
    assert response.status_code != 199
    assert response.status_code != 201
    assert response.status_code != 400
    assert response.status_code != 404
    assert response.status_code != 500
from main import app
from fastapi.testclient import TestClient

def test_health_idempotent_multiple_calls():
    client = TestClient(app)
    for _ in range(3):
        response = client.get('/health/')
        assert response.status_code == 200
        assert response.json() == {'status': 'ok'}
