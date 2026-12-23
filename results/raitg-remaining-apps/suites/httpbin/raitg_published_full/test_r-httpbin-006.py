import json
from httpbin.core import app

def test_put_with_json_body_returns_200_and_all_keys():
    client = app.test_client()
    payload = {'key': 'value', 'number': 42}
    r = client.put('/put', data=json.dumps(payload), content_type='application/json')
    assert r.status_code == 200
    body = json.loads(r.data)
    for key in ('url', 'args', 'headers', 'form', 'data', 'files', 'json', 'origin'):
        assert key in body, f'Missing key: {key}'
    assert body['json'] == {'key': 'value', 'number': 42}
    assert body['form'] == {}
    assert body['args'] == {}
    assert isinstance(body['headers'], dict)
    assert 'Content-Type' in body['headers'] or 'content-type' in {k.lower(): v for k, v in body['headers'].items()}
import json
from httpbin.core import app

def test_put_with_form_data_reflects_form_field():
    client = app.test_client()
    r = client.put('/put', data={'field1': 'hello', 'field2': 'world'}, content_type='application/x-www-form-urlencoded')
    assert r.status_code == 200
    body = json.loads(r.data)
    assert body['form'] == {'field1': 'hello', 'field2': 'world'}
    assert body['json'] is None
    assert body['data'] == ''
    assert body['args'] == {}
    assert 'url' in body
    assert 'headers' in body
    assert 'origin' in body
    assert 'files' in body
import json
from httpbin.core import app

def test_put_with_query_args_reflects_args_field():
    client = app.test_client()
    r = client.put('/put?foo=bar&baz=qux')
    assert r.status_code == 200
    body = json.loads(r.data)
    assert body['args'] == {'foo': 'bar', 'baz': 'qux'}
    assert 'foo=bar' in body['url'] or 'baz=qux' in body['url']
    assert body['form'] == {}
    assert body['json'] is None
    assert body['data'] == ''
    assert 'origin' in body
    assert 'headers' in body
    assert 'files' in body
import json
from httpbin.core import app

def test_get_to_put_endpoint_returns_405():
    client = app.test_client()
    r = client.get('/put')
    assert r.status_code == 405
    assert r.status_code != 200
import json
from httpbin.core import app

def test_post_to_put_endpoint_returns_405():
    client = app.test_client()
    r = client.post('/put', data=json.dumps({'x': 1}), content_type='application/json')
    assert r.status_code == 405
    assert r.status_code != 200
import json
from httpbin.core import app

def test_put_with_empty_body_returns_200_with_null_json_and_empty_data():
    client = app.test_client()
    r = client.put('/put', data='', content_type='application/octet-stream')
    assert r.status_code == 200
    body = json.loads(r.data)
    assert body['json'] is None
    assert body['data'] == ''
    assert body['form'] == {}
    assert body['files'] == {}
    assert body['args'] == {}
    assert 'url' in body
    assert 'origin' in body
    assert 'headers' in body
import json
from httpbin.core import app

def test_put_response_has_exactly_eight_required_keys():
    client = app.test_client()
    r = client.put('/put', data=json.dumps({'test': True}), content_type='application/json')
    assert r.status_code == 200
    body = json.loads(r.data)
    required_keys = {'url', 'args', 'headers', 'form', 'data', 'files', 'json', 'origin'}
    actual_keys = set(body.keys())
    assert required_keys == actual_keys, f'Key mismatch. Missing: {required_keys - actual_keys}, Extra: {actual_keys - required_keys}'
import json
from httpbin.core import app

def test_put_json_field_reflects_nested_payload_exactly():
    client = app.test_client()
    nested = {'level1': {'level2': [1, 2, 3]}, 'flag': True}
    raw = json.dumps(nested)
    r = client.put('/put', data=raw, content_type='application/json')
    assert r.status_code == 200
    body = json.loads(r.data)
    assert body['json'] == {'level1': {'level2': [1, 2, 3]}, 'flag': True}
    assert body['json']['level1']['level2'] == [1, 2, 3]
    assert body['json']['flag'] is True
    assert body['form'] == {}
    assert body['data'] == raw
import json
from httpbin.core import app

def test_put_with_invalid_json_body_sets_json_field_to_null():
    client = app.test_client()
    bad_json = b'{not valid json!!!'
    r = client.put('/put', data=bad_json, content_type='application/json')
    assert r.status_code == 200
    body = json.loads(r.data)
    assert body['json'] is None
    assert body['data'] == bad_json.decode('utf-8')
    assert body['form'] == {}
