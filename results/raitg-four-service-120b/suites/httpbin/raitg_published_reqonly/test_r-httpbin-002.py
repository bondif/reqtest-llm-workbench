from httpbin.core import app
import json
client = app.test_client()

def test_single_query_param_reflected_in_args():
    r = client.get('/get?foo=bar')
    assert r.status_code == 200
    body = json.loads(r.data)
    assert 'args' in body
    assert body['args'] == {'foo': 'bar'}
    assert len(body['args']) == 1
from httpbin.core import app
import json
client = app.test_client()

def test_no_query_params_yields_empty_args():
    r = client.get('/get')
    assert r.status_code == 200
    body = json.loads(r.data)
    assert 'args' in body
    assert body['args'] == {}
    assert isinstance(body['args'], dict)
    assert len(body['args']) == 0
from httpbin.core import app
import json
client = app.test_client()

def test_single_char_key_and_value_boundary():
    r = client.get('/get?a=b')
    assert r.status_code == 200
    body = json.loads(r.data)
    assert 'args' in body
    assert body['args'] == {'a': 'b'}
    assert len(body['args']) == 1
    assert body['args']['a'] == 'b'
from httpbin.core import app
import json
client = app.test_client()

def test_multiple_distinct_query_params_all_reflected():
    r = client.get('/get?key1=val1&key2=val2&key3=val3')
    assert r.status_code == 200
    body = json.loads(r.data)
    assert 'args' in body
    assert body['args']['key1'] == 'val1'
    assert body['args']['key2'] == 'val2'
    assert body['args']['key3'] == 'val3'
    assert len(body['args']) == 3
    assert body['args'] == {'key1': 'val1', 'key2': 'val2', 'key3': 'val3'}
from httpbin.core import app
import json
client = app.test_client()

def test_empty_value_param_reflected_as_empty_string():
    r = client.get('/get?empty=')
    assert r.status_code == 200
    body = json.loads(r.data)
    assert 'args' in body
    assert 'empty' in body['args']
    assert body['args']['empty'] == ''
    assert body['args'] == {'empty': ''}
    assert len(body['args']) == 1
