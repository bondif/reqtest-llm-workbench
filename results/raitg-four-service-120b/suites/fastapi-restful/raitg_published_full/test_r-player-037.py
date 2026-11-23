from main import app
from fastapi.testclient import TestClient
client = TestClient(app, raise_server_exceptions=False)

def test_squad_number_alphabetic_string_returns_422():
    r = client.get('/players/squadnumber/abc')
    assert r.status_code == 422
    body = r.json()
    assert 'detail' in body
from main import app
from fastapi.testclient import TestClient
client = TestClient(app, raise_server_exceptions=False)

def test_squad_number_float_string_returns_422():
    r = client.get('/players/squadnumber/10.5')
    assert r.status_code == 422
    body = r.json()
    assert 'detail' in body
from main import app
from fastapi.testclient import TestClient
client = TestClient(app, raise_server_exceptions=False)

def test_squad_number_special_characters_returns_422():
    r = client.get('/players/squadnumber/!@#')
    assert r.status_code == 422
    body = r.json()
    assert 'detail' in body
from main import app
from fastapi.testclient import TestClient
client = TestClient(app, raise_server_exceptions=False)

def test_squad_number_valid_integer_does_not_return_422():
    r = client.get('/players/squadnumber/99999')
    assert r.status_code == 404
    assert r.status_code != 422
from main import app
from fastapi.testclient import TestClient
client = TestClient(app, raise_server_exceptions=False)

def test_squad_number_empty_string_segment_not_2xx():
    r = client.get('/players/squadnumber/')
    assert r.status_code in (404, 405, 422)
    assert r.status_code != 200
from main import app
from fastapi.testclient import TestClient
client = TestClient(app, raise_server_exceptions=False)

def test_squad_number_alphanumeric_mixed_returns_422():
    r = client.get('/players/squadnumber/10abc')
    assert r.status_code == 422
    body = r.json()
    assert 'detail' in body
    details = body['detail']
    assert isinstance(details, list)
    assert len(details) >= 1
