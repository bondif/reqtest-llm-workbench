from httpbin.core import app
client = app.test_client()

def test_post_form_data_returns_200_with_all_required_keys():
    r = client.post('/post', data={'field1': 'value1'}, content_type='application/x-www-form-urlencoded')
    assert r.status_code == 200
    body = r.get_json()
    assert body is not None
    required_keys = {'url', 'args', 'headers', 'form', 'data', 'files', 'json', 'origin'}
    assert set(body.keys()) >= required_keys
    assert body['form'] == {'field1': 'value1'}
    assert body['json'] is None
    assert body['data'] == ''
    assert isinstance(body['headers'], dict)
    assert isinstance(body['args'], dict)
    assert body['args'] == {}
import json
from httpbin.core import app
client = app.test_client()

def test_post_json_body_reflected_in_json_field():
    payload = {'key': 'val', 'num': 42}
    r = client.post('/post', data=json.dumps(payload), content_type='application/json')
    assert r.status_code == 200
    body = r.get_json()
    assert body is not None
    assert body['json'] == {'key': 'val', 'num': 42}
    assert body['form'] == {}
    assert body['json']['num'] == 42
    assert body['json']['key'] == 'val'
    assert 'url' in body
    assert 'origin' in body
    assert 'headers' in body
    assert 'args' in body
    assert 'files' in body
from httpbin.core import app
client = app.test_client()

def test_post_with_query_args_reflected_in_args_field():
    r = client.post('/post?foo=bar')
    assert r.status_code == 200
    body = r.get_json()
    assert body is not None
    assert body['args'] == {'foo': 'bar'}
    assert body['form'] == {}
    assert body['data'] == ''
    assert body['json'] is None
    assert 'url' in body
    assert 'foo' not in body
from httpbin.core import app
client = app.test_client()

def test_get_method_on_post_endpoint_returns_405():
    r = client.get('/post')
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 404
    assert r.status_code != 500
from httpbin.core import app
client = app.test_client()

def test_post_empty_body_returns_all_required_keys_with_empty_values():
    r = client.post('/post')
    assert r.status_code == 200
    body = r.get_json()
    assert body is not None
    for key in ('url', 'args', 'headers', 'form', 'data', 'files', 'json', 'origin'):
        assert key in body, f'Missing key: {key}'
    assert body['form'] == {}
    assert body['data'] == ''
    assert body['json'] is None
    assert body['files'] == {}
    assert body['args'] == {}
    assert isinstance(body['headers'], dict)
    assert len(body['headers']) > 0
from io import BytesIO
from httpbin.core import app
client = app.test_client()

def test_post_multipart_file_upload_reflected_in_files_field():
    file_content = b'hello file'
    data = {'upload': (BytesIO(file_content), 'test.txt'), 'field': 'val'}
    r = client.post('/post', data=data, content_type='multipart/form-data')
    assert r.status_code == 200
    body = r.get_json()
    assert body is not None
    assert 'files' in body
    assert 'upload' in body['files']
    assert body['form'] == {'field': 'val'}
    assert body['json'] is None
    assert 'url' in body
    assert 'origin' in body
from httpbin.core import app
client = app.test_client()

def test_post_url_field_contains_post_path():
    r = client.post('/post')
    assert r.status_code == 200
    body = r.get_json()
    assert body is not None
    assert 'url' in body
    assert isinstance(body['url'], str)
    assert len(body['url']) > 0
    assert '/post' in body['url']
    assert body['url'] != ''
from httpbin.core import app
client = app.test_client()

def test_put_method_on_post_endpoint_returns_405():
    r = client.put('/post', data='body')
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 404
    assert r.status_code != 500
from httpbin.core import app
client = app.test_client()

def test_post_response_content_type_is_json():
    r = client.post('/post')
    assert r.status_code == 200
    ct = r.headers.get('Content-Type', '')
    assert 'application/json' in ct
    body = r.get_json()
    assert body is not None
    assert isinstance(body, dict)
from httpbin.core import app
client = app.test_client()

def test_post_headers_field_reflects_request_headers():
    r = client.post('/post', headers={'X-Test-Header': 'sentinel-value'})
    assert r.status_code == 200
    body = r.get_json()
    assert body is not None
    assert 'headers' in body
    hdrs = body['headers']
    assert isinstance(hdrs, dict)
    found = {k.lower(): v for k, v in hdrs.items()}
    assert 'x-test-header' in found
    assert found['x-test-header'] == 'sentinel-value'
