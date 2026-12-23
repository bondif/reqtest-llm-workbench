from httpbin.core import app as _app
import json

def test_get_returns_200_with_required_keys():
    client = _app.test_client()
    r = client.get('/get')
    assert r.status_code == 200
    ct = r.headers.get('Content-Type', '')
    assert 'application/json' in ct
    body = json.loads(r.data)
    assert 'url' in body
    assert isinstance(body['url'], str)
    assert body['url'].endswith('/get')
    assert 'args' in body
    assert body['args'] == {}
    assert 'headers' in body
    assert isinstance(body['headers'], dict)
    assert 'origin' in body
    assert isinstance(body['origin'], str)
    assert len(body['origin']) > 0
from httpbin.core import app as _app

def test_post_to_get_endpoint_returns_405():
    client = _app.test_client()
    r = client.post('/get')
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 400
    assert r.status_code != 404
    assert r.status_code != 500

def test_put_to_get_endpoint_returns_405():
    client = _app.test_client()
    r = client.put('/get')
    assert r.status_code == 405

def test_delete_to_get_endpoint_returns_405():
    client = _app.test_client()
    r = client.delete('/get')
    assert r.status_code == 405
from httpbin.core import app as _app
import json

def test_get_with_single_query_arg():
    client = _app.test_client()
    r = client.get('/get?foo=bar')
    assert r.status_code == 200
    body = json.loads(r.data)
    assert body['args'] == {'foo': 'bar'}
    assert 'foo=bar' in body['url']

def test_get_with_no_query_args_empty_dict():
    client = _app.test_client()
    r = client.get('/get')
    assert r.status_code == 200
    body = json.loads(r.data)
    assert body['args'] == {}
    assert len(body['args']) == 0

def test_get_with_two_query_args():
    client = _app.test_client()
    r = client.get('/get?a=1&b=2')
    assert r.status_code == 200
    body = json.loads(r.data)
    assert body['args'] == {'a': '1', 'b': '2'}
    assert len(body['args']) == 2
