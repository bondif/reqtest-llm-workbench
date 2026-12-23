from main import app
from fastapi.testclient import TestClient

def test_put_player_no_body_returns_422():
    client = TestClient(app, raise_server_exceptions=False)
    response = client.put('/players/squadnumber/10', headers={'Content-Type': 'application/json'}, content=None)
    assert response.status_code == 422
from main import app
from fastapi.testclient import TestClient
import json

def test_put_player_valid_body_does_not_return_422():
    client = TestClient(app, raise_server_exceptions=False)
    payload = {'firstName': 'Lionel', 'lastName': 'Messi', 'squadNumber': 10, 'position': 'Forward'}
    response = client.put('/players/squadnumber/10', content=json.dumps(payload), headers={'Content-Type': 'application/json'})
    assert response.status_code != 422
from main import app
from fastapi.testclient import TestClient
import json

def test_put_player_empty_json_object_returns_422():
    client = TestClient(app, raise_server_exceptions=False)
    response = client.put('/players/squadnumber/10', content=json.dumps({}), headers={'Content-Type': 'application/json'})
    assert response.status_code == 422
from main import app
from fastapi.testclient import TestClient

def test_put_player_no_content_type_no_body_returns_422():
    client = TestClient(app, raise_server_exceptions=False)
    response = client.put('/players/squadnumber/99')
    assert response.status_code == 422
from main import app
from fastapi.testclient import TestClient
import json

def test_put_player_partial_body_missing_required_fields_returns_422():
    client = TestClient(app, raise_server_exceptions=False)
    payload = {'middleName': 'Andres', 'team': 'Inter Miami'}
    response = client.put('/players/squadnumber/10', content=json.dumps(payload), headers={'Content-Type': 'application/json'})
    assert response.status_code == 422
