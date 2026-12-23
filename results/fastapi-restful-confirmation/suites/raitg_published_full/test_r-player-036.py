from main import app
from fastapi.testclient import TestClient

def test_delete_players_collection_returns_405():
    client = TestClient(app, raise_server_exceptions=False)
    response = client.delete('/players/')
    assert response.status_code == 405, f'Expected 405 Method Not Allowed, got {response.status_code}'
from main import app
from fastapi.testclient import TestClient

def test_get_players_collection_returns_200_not_405():
    client = TestClient(app, raise_server_exceptions=False)
    response = client.get('/players/')
    assert response.status_code == 200, f'Expected 200 for GET /players/, got {response.status_code}'
    assert response.status_code != 405, 'GET /players/ must not return 405'
from main import app
from fastapi.testclient import TestClient

def test_delete_players_item_endpoint_not_405():
    client = TestClient(app, raise_server_exceptions=False)
    response = client.delete('/players/squadnumber/99')
    assert response.status_code != 405, f'DELETE on item endpoint must not return 405, got {response.status_code}'
    assert response.status_code == 404, f'Expected 404 for non-existent squad number, got {response.status_code}'
from main import app
from fastapi.testclient import TestClient

def test_delete_players_collection_response_body_method_not_allowed():
    client = TestClient(app, raise_server_exceptions=False)
    response = client.delete('/players/')
    assert response.status_code == 405, f'Expected 405, got {response.status_code}'
    body = response.json()
    assert 'detail' in body, f"Expected 'detail' key in response body, got {body}"
    assert body['detail'] == 'Method Not Allowed', f"Expected detail='Method Not Allowed', got {body['detail']}"
from main import app
from fastapi.testclient import TestClient

def test_post_players_collection_not_405_confirming_method_specificity():
    client = TestClient(app, raise_server_exceptions=False)
    response = client.post('/players/', json={})
    assert response.status_code != 405, f'POST /players/ must not return 405, got {response.status_code}'
    assert response.status_code == 422, f'Expected 422 for empty body POST, got {response.status_code}'
