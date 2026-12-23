from httpbin.core import app
client = app.test_client()

def test_put_method_returns_200_on_put_endpoint():
    r = client.put('/put')
    assert r.status_code == 200
    data = r.get_json()
    assert isinstance(data, dict)
    assert 'url' in data
    assert 'args' in data
    assert 'form' in data
    assert 'data' in data
    assert 'headers' in data
    assert 'files' in data
    assert 'json' in data
from httpbin.core import app
client = app.test_client()

def test_get_method_returns_405_on_put_endpoint():
    r = client.get('/put')
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 404
    assert r.status_code != 400
from httpbin.core import app
client = app.test_client()

def test_post_method_returns_405_on_put_endpoint():
    r = client.post('/put', data='{"key": "value"}', content_type='application/json')
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 201
from httpbin.core import app
client = app.test_client()

def test_delete_method_returns_405_on_put_endpoint():
    r = client.delete('/put')
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 204
from httpbin.core import app
client = app.test_client()

def test_patch_method_returns_405_on_put_endpoint():
    r = client.patch('/put')
    assert r.status_code == 405
    assert r.status_code != 200
from httpbin.core import app
client = app.test_client()

def test_put_endpoint_allow_header_contains_put_only():
    r = client.get('/put')
    assert r.status_code == 405
    allow = r.headers.get('Allow', '')
    assert 'PUT' in allow
    assert 'GET' not in allow
    assert 'POST' not in allow
    assert 'DELETE' not in allow
    assert 'PATCH' not in allow
from httpbin.core import app
import json
client = app.test_client()

def test_put_with_json_body_returns_200_and_echoes_json():
    payload = '{"foo": "bar"}'
    r = client.put('/put', data=payload, content_type='application/json')
    assert r.status_code == 200
    data = r.get_json()
    assert data is not None
    assert data['json'] == {'foo': 'bar'}
    assert data['json']['foo'] == 'bar'
from httpbin.core import app
client = app.test_client()

def test_head_method_returns_405_on_put_endpoint():
    r = client.head('/put')
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 404
from httpbin.core import app
client = app.test_client()

def test_put_status_code_is_exactly_200_not_201_or_204():
    r = client.put('/put')
    assert r.status_code == 200
    assert r.status_code != 201
    assert r.status_code != 204
    assert r.status_code != 405
from httpbin.core import app
client = app.test_client()

def test_wrong_method_status_code_is_exactly_405_not_400_or_403_or_404():
    r = client.post('/put')
    assert r.status_code == 405
    assert r.status_code != 400
    assert r.status_code != 403
    assert r.status_code != 404
    assert r.status_code != 406
    assert r.status_code != 500
