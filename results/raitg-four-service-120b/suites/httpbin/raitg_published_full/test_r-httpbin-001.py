from httpbin.core import app
import json

def test_get_get_returns_200_with_required_keys():
    client = app.test_client()
    r = client.get('/get')
    assert r.status_code == 200
    ct = r.headers.get('Content-Type', '')
    assert 'application/json' in ct
    body = json.loads(r.data)
    assert set(body.keys()) == {'url', 'args', 'headers', 'origin'}
    assert body['args'] == {}
    assert isinstance(body['url'], str)
    assert len(body['url']) > 0
    assert isinstance(body['origin'], str)
    assert isinstance(body['headers'], dict)
from httpbin.core import app
import json

def test_get_get_reflects_query_args_exactly():
    client = app.test_client()
    r = client.get('/get?foo=bar&baz=qux')
    assert r.status_code == 200
    body = json.loads(r.data)
    assert body['args'] == {'foo': 'bar', 'baz': 'qux'}
    assert 'foo=bar' in body['url'] or 'baz=qux' in body['url']
from httpbin.core import app
import json

def test_get_get_no_extra_keys_in_response():
    client = app.test_client()
    r = client.get('/get')
    assert r.status_code == 200
    body = json.loads(r.data)
    expected_keys = {'url', 'args', 'headers', 'origin'}
    forbidden_keys = {'form', 'data', 'files', 'json', 'method'}
    assert set(body.keys()) == expected_keys
    assert len(body.keys()) == 4
    for k in forbidden_keys:
        assert k not in body
from httpbin.core import app

def test_post_to_get_endpoint_returns_405():
    client = app.test_client()
    r = client.post('/get')
    assert r.status_code == 405
from httpbin.core import app

def test_put_to_get_endpoint_returns_405():
    client = app.test_client()
    r = client.put('/get')
    assert r.status_code == 405
from httpbin.core import app

def test_delete_to_get_endpoint_returns_405():
    client = app.test_client()
    r = client.delete('/get')
    assert r.status_code == 405
from httpbin.core import app

def test_patch_to_get_endpoint_returns_405():
    client = app.test_client()
    r = client.patch('/get')
    assert r.status_code == 405
from httpbin.core import app
import json

def test_get_get_with_single_query_param_boundary():
    client = app.test_client()
    r = client.get('/get?k=v')
    assert r.status_code == 200
    body = json.loads(r.data)
    assert body['args'] == {'k': 'v'}
    assert len(body['args']) == 1
    assert body['args']['k'] == 'v'
from httpbin.core import app
import json

def test_get_get_empty_args_boundary():
    client = app.test_client()
    r = client.get('/get')
    assert r.status_code == 200
    body = json.loads(r.data)
    assert body['args'] == {}
    assert len(body['args']) == 0
from httpbin.core import app
import json

def test_get_get_headers_reflected_in_response():
    client = app.test_client()
    r = client.get('/get', headers={'X-Test-Header': 'sentinel123'})
    assert r.status_code == 200
    body = json.loads(r.data)
    assert isinstance(body['headers'], dict)
    headers_lower = {k.lower(): v for k, v in body['headers'].items()}
    assert headers_lower.get('x-test-header') == 'sentinel123'
from httpbin.core import app
import json

def test_get_get_url_field_contains_get_path():
    client = app.test_client()
    r = client.get('/get')
    assert r.status_code == 200
    body = json.loads(r.data)
    assert 'url' in body
    assert isinstance(body['url'], str)
    assert '/get' in body['url']
    assert len(body['url']) > 0
from httpbin.core import app
import json

def test_get_get_origin_field_is_string():
    client = app.test_client()
    r = client.get('/get')
    assert r.status_code == 200
    body = json.loads(r.data)
    assert 'origin' in body
    assert body['origin'] is not None
    assert isinstance(body['origin'], str)
from httpbin.core import app

def test_get_get_status_not_404_or_500():
    client = app.test_client()
    r = client.get('/get')
    assert r.status_code == 200
    assert r.status_code != 404
    assert r.status_code != 500
    assert r.status_code != 201
    assert r.status_code != 204
from httpbin.core import app
import json

def test_get_get_with_multiple_query_params_boundary():
    client = app.test_client()
    r = client.get('/get?a=1&b=2')
    assert r.status_code == 200
    body = json.loads(r.data)
    assert body['args'] == {'a': '1', 'b': '2'}
    assert len(body['args']) == 2
    assert body['args']['a'] == '1'
    assert body['args']['b'] == '2'
