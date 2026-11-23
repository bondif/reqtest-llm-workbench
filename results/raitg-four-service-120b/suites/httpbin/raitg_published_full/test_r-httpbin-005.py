from httpbin.core import app
client = app.test_client()

def test_post_method_returns_200():
    r = client.post('/post')
    assert r.status_code == 200
    data = r.get_json()
    assert isinstance(data, dict)
    for key in ('url', 'args', 'form', 'data', 'origin', 'headers', 'files', 'json'):
        assert key in data
from httpbin.core import app
client = app.test_client()

def test_get_on_post_endpoint_returns_405():
    r = client.get('/post')
    assert r.status_code == 405
from httpbin.core import app
client = app.test_client()

def test_put_on_post_endpoint_returns_405():
    r = client.put('/post')
    assert r.status_code == 405
from httpbin.core import app
client = app.test_client()

def test_patch_on_post_endpoint_returns_405():
    r = client.patch('/post')
    assert r.status_code == 405
from httpbin.core import app
client = app.test_client()

def test_delete_on_post_endpoint_returns_405():
    r = client.delete('/post')
    assert r.status_code == 405
from httpbin.core import app
client = app.test_client()

def test_head_on_post_endpoint_returns_405():
    r = client.head('/post')
    assert r.status_code == 405
from httpbin.core import app
client = app.test_client()

def test_options_on_post_endpoint_allow_header():
    r = client.options('/post')
    allow = r.headers.get('Allow', '')
    allowed_methods = [m.strip().upper() for m in allow.split(',')]
    assert 'POST' in allowed_methods
    assert 'GET' not in allowed_methods
    assert 'PUT' not in allowed_methods
    assert 'DELETE' not in allowed_methods
    assert 'PATCH' not in allowed_methods
from httpbin.core import app
import json
client = app.test_client()

def test_post_with_json_body_returns_200_and_json_key():
    payload = {'key': 'value'}
    r = client.post('/post', data=json.dumps(payload), content_type='application/json')
    assert r.status_code == 200
    data = r.get_json()
    assert data['json'] == {'key': 'value'}
from httpbin.core import app
client = app.test_client()

def test_wrong_methods_all_return_exactly_405_not_other_4xx():
    methods = [client.get, client.put, client.patch, client.delete]
    for method_fn in methods:
        r = method_fn('/post')
        assert r.status_code == 405, f'Expected 405 but got {r.status_code}'
        assert r.status_code != 400
        assert r.status_code != 403
        assert r.status_code != 404
        assert r.status_code != 500
