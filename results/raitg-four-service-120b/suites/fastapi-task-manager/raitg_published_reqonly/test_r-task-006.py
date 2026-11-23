from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_skip_zero_returns_200():
    r = client.get('/tasks/?skip=0')
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body, list)

from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_skip_negative_one_returns_422():
    r = client.get('/tasks/?skip=-1')
    assert r.status_code == 422
    body = r.json()
    assert 'detail' in body
    assert isinstance(body['detail'], list)
    assert len(body['detail']) >= 1

from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_skip_boundary_minus_one_vs_zero():
    r_neg = client.get('/tasks/?skip=-1')
    assert r_neg.status_code == 422
    body_neg = r_neg.json()
    assert 'detail' in body_neg

    r_zero = client.get('/tasks/?skip=0')
    assert r_zero.status_code == 200
    assert isinstance(r_zero.json(), list)

    r_deep = client.get('/tasks/?skip=-100')
    assert r_deep.status_code == 422
    body_deep = r_deep.json()
    assert 'detail' in body_deep