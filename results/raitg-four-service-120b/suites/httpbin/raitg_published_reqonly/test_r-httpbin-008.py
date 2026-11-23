from httpbin.core import app
import json

def test_patch_with_json_body_returns_200_and_all_required_fields():
    client = app.test_client()
    payload = json.dumps({'key': 'value'})
    r = client.patch('/patch', data=payload, content_type='application/json')
    assert r.status_code == 200
    body = json.loads(r.data)
    for field in ('url', 'args', 'headers', 'form', 'data', 'files', 'json', 'origin'):
        assert field in body, f'Missing field: {field}'
    assert body['json'] == {'key': 'value'}
    assert body['args'] == {}
    assert body['form'] == {}
    assert '/patch' in body['url']
from httpbin.core import app
import json

def test_patch_endpoint_rejects_wrong_method_with_405():
    client = app.test_client()
    r = client.get('/patch')
    assert r.status_code == 405
    assert r.status_code != 200
from httpbin.core import app
import json

def test_patch_with_empty_body_returns_200_and_empty_payload_fields():
    client = app.test_client()
    r = client.patch('/patch', data='', content_type='application/octet-stream')
    assert r.status_code == 200
    body = json.loads(r.data)
    required_keys = {'url', 'args', 'headers', 'form', 'data', 'files', 'json', 'origin'}
    assert set(body.keys()) >= required_keys
    assert body['json'] is None
    assert body['form'] == {}
    assert body['args'] == {}
    assert body['data'] == '' or body['data'] == b''
    assert '/patch' in body['url']
from httpbin.core import app
import json

def test_patch_with_form_data_reflects_form_fields():
    client = app.test_client()
    r = client.patch('/patch', data={'field1': 'hello', 'field2': 'world'}, content_type='application/x-www-form-urlencoded')
    assert r.status_code == 200
    body = json.loads(r.data)
    for field in ('url', 'args', 'headers', 'form', 'data', 'files', 'json', 'origin'):
        assert field in body
    assert body['form'] == {'field1': 'hello', 'field2': 'world'}
    assert body['json'] is None
    assert body['data'] == ''
    assert body['args'] == {}
from httpbin.core import app
import json

def test_patch_with_query_args_reflects_args_field():
    client = app.test_client()
    r = client.patch('/patch?foo=bar&baz=1')
    assert r.status_code == 200
    body = json.loads(r.data)
    for field in ('url', 'args', 'headers', 'form', 'data', 'files', 'json', 'origin'):
        assert field in body
    assert body['args'] == {'foo': 'bar', 'baz': '1'}
    assert 'foo=bar' in body['url']
    assert body['form'] == {}
    assert body['json'] is None
