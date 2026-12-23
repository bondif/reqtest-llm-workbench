import json
from httpbin.core import app

client = app.test_client()

def test_put_json_body_returns_200_with_all_required_fields():
    payload = json.dumps({"key": "value"})
    r = client.put(
        '/put',
        data=payload,
        content_type='application/json'
    )
    assert r.status_code == 200
    body = json.loads(r.data)
    for field in ('url', 'args', 'headers', 'form', 'data', 'files', 'json', 'origin'):
        assert field in body, f"Missing field: {field}"
    assert body['json'] == {"key": "value"}
    assert 'put' in body['url']
    assert body['form'] == {}
    assert body['args'] == {}


import json
from httpbin.core import app

client = app.test_client()

def test_put_wrong_method_post_returns_405():
    r = client.post('/put', data='{"key": "value"}', content_type='application/json')
    assert r.status_code == 405
    try:
        body = json.loads(r.data)
        assert 'json' not in body or body.get('json') != {"key": "value"}
    except (ValueError, KeyError):
        pass


import json
from httpbin.core import app

client = app.test_client()

def test_put_empty_body_returns_200_with_required_keys_and_empty_payload():
    r = client.put('/put')
    assert r.status_code == 200
    body = json.loads(r.data)
    for field in ('url', 'args', 'headers', 'form', 'data', 'files', 'json', 'origin'):
        assert field in body, f"Missing field: {field}"
    assert body['json'] is None
    assert body['data'] == ''
    assert body['form'] == {}
    assert body['args'] == {}
    assert body['files'] == {}


import json
from httpbin.core import app

client = app.test_client()

def test_put_form_encoded_body_populates_form_field_not_json():
    r = client.put(
        '/put',
        data={'field1': 'hello', 'field2': 'world'},
        content_type='application/x-www-form-urlencoded'
    )
    assert r.status_code == 200
    body = json.loads(r.data)
    assert body['form'] == {'field1': 'hello', 'field2': 'world'}
    assert body['json'] is None
    assert body['data'] == ''
    assert body['args'] == {}
    assert body['files'] == {}


import json
from httpbin.core import app

client = app.test_client()

def test_put_with_query_args_reflects_args_field():
    payload = json.dumps({"x": 1})
    r = client.put(
        '/put?foo=bar&baz=1',
        data=payload,
        content_type='application/json'
    )
    assert r.status_code == 200
    body = json.loads(r.data)
    assert body['args'] == {'foo': 'bar', 'baz': '1'}
    assert body['json'] == {'x': 1}
    assert 'foo=bar' in body['url']
    assert body['form'] == {}
    assert body['files'] == {}
