from httpbin.core import app as _app

def test_get_method_returns_200_with_payload():
    client = _app.test_client()
    r = client.get('/get')
    assert r.status_code == 200
    assert r.content_type == 'application/json'
    data = r.get_json()
    assert isinstance(data, dict)
    assert 'url' in data
    assert 'headers' in data
    assert 'args' in data
    assert 'origin' in data
from httpbin.core import app as _app

def test_post_to_get_endpoint_returns_405():
    client = _app.test_client()
    r = client.post('/get', data='{"key": "value"}', content_type='application/json')
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 400
    assert r.status_code != 404
    assert r.status_code != 500
from httpbin.core import app as _app

def test_all_non_get_methods_return_405():
    client = _app.test_client()
    non_get_methods = [('PUT', client.put), ('DELETE', client.delete), ('PATCH', client.patch)]
    for method_name, method_fn in non_get_methods:
        r = method_fn('/get')
        assert r.status_code == 405, f'{method_name} /get expected 405, got {r.status_code}'
        assert r.status_code != 200, f'{method_name} /get must not return 200'
    r_post = client.post('/get')
    assert r_post.status_code == 405
    r_get = client.get('/get')
    assert r_get.status_code == 200
from httpbin.core import app as _app

def test_get_returns_200_not_405_boundary():
    client = _app.test_client()
    r = client.get('/get')
    assert r.status_code == 200
    assert r.status_code != 405
    assert r.status_code != 404
    data = r.get_json()
    assert data['args'] == {}
    r2 = client.get('/get?foo=bar')
    assert r2.status_code == 200
    data2 = r2.get_json()
    assert data2['args'] == {'foo': 'bar'}
