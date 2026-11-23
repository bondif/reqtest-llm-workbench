from main import app
from fastapi.testclient import TestClient

def test_health_get_returns_200():
    client = TestClient(app)
    response = client.get('/health/')
    assert response.status_code == 200
from main import app
from fastapi.testclient import TestClient

def test_health_post_returns_405():
    client = TestClient(app)
    response = client.post('/health/')
    assert response.status_code == 405
    assert response.status_code != 200
import time
from main import app
from fastapi.testclient import TestClient

def test_health_response_time_under_one_second():
    client = TestClient(app)
    start = time.monotonic()
    response = client.get('/health/')
    elapsed_ms = (time.monotonic() - start) * 1000
    assert response.status_code == 200
    assert elapsed_ms < 1000, f'Expected < 1000 ms but got {elapsed_ms:.2f} ms'
    assert elapsed_ms >= 0
from main import app
from fastapi.testclient import TestClient

def test_health_response_body_is_valid_json():
    client = TestClient(app)
    response = client.get('/health/')
    assert response.status_code == 200
    body = response.json()
    assert body is not None
    assert isinstance(body, dict)
from main import app
from fastapi.testclient import TestClient

def test_wrong_path_returns_404_not_2xx():
    client = TestClient(app)
    response = client.get('/healthz/')
    assert response.status_code == 404
    assert response.status_code != 200
from main import app
from fastapi.testclient import TestClient

def test_health_status_code_is_exactly_200_not_201_or_204():
    client = TestClient(app)
    response = client.get('/health/')
    assert response.status_code == 200
    assert response.status_code != 201
    assert response.status_code != 204
    assert response.status_code != 299
from main import app
from fastapi.testclient import TestClient

def test_health_repeated_calls_all_return_200():
    client = TestClient(app)
    for _ in range(3):
        response = client.get('/health/')
        assert response.status_code == 200
