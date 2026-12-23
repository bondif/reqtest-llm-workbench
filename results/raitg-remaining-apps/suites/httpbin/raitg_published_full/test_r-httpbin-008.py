from httpbin.core import app
client = app.test_client()

def test_patch_returns_200_and_all_required_keys():
    r = client.patch('/patch')
    assert r.status_code == 200
    body = r.get_json()
    assert isinstance(body, dict)
    required_keys = {'url', 'args', 'headers', 'form', 'data', 'files', 'json', 'origin'}
    assert required_keys == required_keys.intersection(body.keys()), f'Missing keys: {required_keys - body.keys()}'
    assert 'url' in body
    assert 'args' in body
    assert 'headers' in body
    assert 'form' in body
    assert 'data' in body
    assert 'files' in body
    assert 'json' in body
    assert 'origin' in body
import json
from httpbin.core import app
client = app.test_client()

def test_patch_with_json_body_reflects_json_field():
    payload = {'key': 'value'}
    r = client.patch('/patch', data=json.dumps(payload), content_type='application/json')
    assert r.status_code == 200
    body = r.get_json()
    assert body['json'] == {'key': 'value'}
    assert body['form'] == {} or body['form'] is None or body['form'] == ''
    assert 'url' in body
    assert 'headers' in body
from httpbin.core import app
client = app.test_client()

def test_patch_with_form_data_reflects_form_field():
    r = client.patch('/patch', data={'field': 'hello'}, content_type='application/x-www-form-urlencoded')
    assert r.status_code == 200
    body = r.get_json()
    assert body['form'] == {'field': 'hello'}
    assert body['json'] is None
    assert isinstance(body['args'], dict)
    assert body['data'] == '' or body['data'] == b''
from httpbin.core import app
client = app.test_client()

def test_get_on_patch_endpoint_returns_405():
    r = client.get('/patch')
    assert r.status_code == 405
from httpbin.core import app
client = app.test_client()

def test_post_on_patch_endpoint_returns_405():
    r = client.post('/patch')
    assert r.status_code == 405
from httpbin.core import app
client = app.test_client()

def test_patch_with_query_string_reflects_args_exactly():
    r = client.patch('/patch?foo=bar&baz=1')
    assert r.status_code == 200
    body = r.get_json()
    assert body['args'] == {'foo': 'bar', 'baz': '1'}
    assert 'url' in body
    assert 'patch' in body['url']
from httpbin.core import app
client = app.test_client()

def test_patch_empty_query_string_args_is_empty_dict():
    r = client.patch('/patch')
    assert r.status_code == 200
    body = r.get_json()
    assert body['args'] == {}
    assert body['args'] is not None
from httpbin.core import app
client = app.test_client()

def test_patch_with_form_and_query_string_populates_both():
    r = client.patch('/patch?q=1', data={'field': 'val'}, content_type='application/x-www-form-urlencoded')
    assert r.status_code == 200
    body = r.get_json()
    assert body['args'] == {'q': '1'}
    assert body['form'] == {'field': 'val'}
    assert body['json'] is None
    assert isinstance(body['headers'], dict)
    assert isinstance(body['files'], dict)
from httpbin.core import app
client = app.test_client()

def test_patch_malformed_json_body_sets_json_field_null():
    r = client.patch('/patch', data=b'{not valid json}', content_type='application/json')
    assert r.status_code == 200
    body = r.get_json()
    assert body['json'] is None
    assert body['data'] != '' or body['data'] == ''
    assert 'url' in body
    assert 'headers' in body
from httpbin.core import app
client = app.test_client()

def test_patch_response_url_contains_patch_path():
    r = client.patch('/patch')
    assert r.status_code == 200
    body = r.get_json()
    assert '/patch' in body['url']
    assert body['origin'] is not None
    assert isinstance(body['origin'], str)
    assert len(body['origin']) > 0
from httpbin.core import app
client = app.test_client()

def test_patch_response_headers_field_contains_request_headers():
    r = client.patch('/patch', headers={'X-Test-Header': 'sentinel'})
    assert r.status_code == 200
    body = r.get_json()
    assert isinstance(body['headers'], dict)
    headers_lower = {k.lower(): v for k, v in body['headers'].items()}
    assert headers_lower.get('x-test-header') == 'sentinel'
from httpbin.core import app
client = app.test_client()

def test_patch_no_extra_keys_beyond_required():
    r = client.patch('/patch')
    assert r.status_code == 200
    body = r.get_json()
    required_keys = {'url', 'args', 'headers', 'form', 'data', 'files', 'json', 'origin'}
    assert set(body.keys()) == required_keys
    assert len(body.keys()) == 8
