from httpbin.core import app
client = app.test_client()

def test_delete_plain_returns_200_with_required_keys():
    r = client.delete('/delete')
    assert r.status_code == 200
    body = r.get_json()
    required_keys = {'url', 'args', 'headers', 'form', 'data', 'files', 'json', 'origin'}
    assert set(body.keys()) == required_keys
    assert body['args'] == {}
    assert body['form'] == {}
    assert body['data'] == ''
    assert body['json'] is None
    assert isinstance(body['headers'], dict)
    assert isinstance(body['origin'], str)
    assert '/delete' in body['url']
import json
from httpbin.core import app
client = app.test_client()

def test_delete_with_json_body_reflects_json_field():
    payload = json.dumps({'key': 'value'})
    r = client.delete('/delete', data=payload, content_type='application/json')
    assert r.status_code == 200
    body = r.get_json()
    assert body['json'] == {'key': 'value'}
    assert body['form'] == {}
    assert body['data'] == payload
    assert body['args'] == {}
from httpbin.core import app
client = app.test_client()

def test_delete_with_query_args_reflects_args_field():
    r = client.delete('/delete?foo=bar&baz=qux')
    assert r.status_code == 200
    body = r.get_json()
    assert body['args'] == {'foo': 'bar', 'baz': 'qux'}
    assert body['json'] is None
    assert body['data'] == ''
    assert body['form'] == {}
from httpbin.core import app
client = app.test_client()

def test_get_on_delete_endpoint_returns_405():
    r = client.get('/delete')
    assert r.status_code == 405
    assert r.status_code != 200
from httpbin.core import app
client = app.test_client()

def test_post_on_delete_endpoint_returns_405():
    r = client.post('/delete')
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 404
from httpbin.core import app
client = app.test_client()

def test_delete_empty_body_data_field_is_empty_string():
    r = client.delete('/delete', data=b'')
    assert r.status_code == 200
    body = r.get_json()
    assert body['data'] == ''
    assert body['json'] is None
    assert body['form'] == {}
    assert body['args'] == {}
    assert 'url' in body
    assert 'headers' in body
    assert 'origin' in body
    assert 'files' in body
from httpbin.core import app
client = app.test_client()

def test_delete_response_content_type_is_json():
    r = client.delete('/delete')
    assert r.status_code == 200
    ct = r.headers.get('Content-Type', '')
    assert 'application/json' in ct
from httpbin.core import app
client = app.test_client()

def test_delete_custom_header_reflected_in_headers_field():
    r = client.delete('/delete', headers={'X-Test-Header': 'sentinel-value'})
    assert r.status_code == 200
    body = r.get_json()
    hdrs = {k.lower(): v for k, v in body['headers'].items()}
    assert hdrs.get('x-test-header') == 'sentinel-value'
from httpbin.core import app
client = app.test_client()

def test_delete_url_field_contains_delete_path():
    r = client.delete('/delete')
    assert r.status_code == 200
    body = r.get_json()
    url = body.get('url', '')
    assert isinstance(url, str)
    assert len(url) > 0
    assert url.endswith('/delete')
from httpbin.core import app
client = app.test_client()

def test_delete_with_form_data_reflects_form_field():
    r = client.delete('/delete', data={'field1': 'alpha'}, content_type='application/x-www-form-urlencoded')
    assert r.status_code == 200
    body = r.get_json()
    assert body['form'] == {'field1': 'alpha'}
    assert body['json'] is None
    assert body['data'] == ''
