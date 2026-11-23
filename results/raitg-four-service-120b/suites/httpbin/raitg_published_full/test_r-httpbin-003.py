from httpbin.core import app

def test_get_on_get_endpoint_returns_200_with_expected_keys():
    client = app.test_client()
    r = client.get('/get')
    assert r.status_code == 200
    data = r.get_json()
    assert isinstance(data, dict)
    assert 'url' in data
    assert 'args' in data
    assert 'headers' in data
    assert 'origin' in data
    assert set(data.keys()) == {'url', 'args', 'headers', 'origin'}
from httpbin.core import app

def test_post_on_get_endpoint_returns_405():
    client = app.test_client()
    r = client.post('/get')
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 404
    assert r.status_code != 400
from httpbin.core import app

def test_put_on_get_endpoint_returns_405():
    client = app.test_client()
    r = client.put('/get')
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 404
from httpbin.core import app

def test_delete_on_get_endpoint_returns_405():
    client = app.test_client()
    r = client.delete('/get')
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 404
from httpbin.core import app

def test_patch_on_get_endpoint_returns_405():
    client = app.test_client()
    r = client.patch('/get')
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 404
from httpbin.core import app

def test_head_on_get_endpoint_returns_200():
    client = app.test_client()
    r = client.head('/get')
    assert r.status_code == 200
    assert r.data == b''
from httpbin.core import app

def test_get_with_query_params_returns_200_and_args_reflected():
    client = app.test_client()
    r = client.get('/get?foo=bar&baz=qux')
    assert r.status_code == 200
    data = r.get_json()
    assert data['args'] == {'foo': 'bar', 'baz': 'qux'}
    assert data['args']['foo'] == 'bar'
    assert data['args']['baz'] == 'qux'
from httpbin.core import app

def test_all_non_get_methods_return_exactly_405():
    client = app.test_client()
    methods = {'POST': client.post, 'PUT': client.put, 'DELETE': client.delete, 'PATCH': client.patch}
    for method_name, method_fn in methods.items():
        r = method_fn('/get')
        assert r.status_code == 405, f'{method_name} /get expected 405, got {r.status_code}'
        assert r.status_code != 200
        assert r.status_code != 404
        assert r.status_code != 400
        assert r.status_code != 500
