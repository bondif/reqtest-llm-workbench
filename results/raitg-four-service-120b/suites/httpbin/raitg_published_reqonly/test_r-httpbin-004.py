from httpbin.core import app
client = app.test_client()

def test_post_form_data_returns_200_with_all_required_keys():
    r = client.post('/post', data={'name': 'Alice'}, content_type='application/x-www-form-urlencoded')
    assert r.status_code == 200
    ct = r.headers.get('Content-Type', '')
    assert 'application/json' in ct
    body = r.get_json()
    for key in ('url', 'args', 'headers', 'form', 'data', 'files', 'json', 'origin'):
        assert key in body, f'Missing key: {key}'
    assert body['form'] == {'name': 'Alice'}
    assert body['data'] == ''
    assert body['json'] is None
    assert body['args'] == {}
import json as _json
from httpbin.core import app
client = app.test_client()

def test_post_json_body_reflects_json_key_and_clears_form():
    payload = {'score': 42}
    r = client.post('/post', data=_json.dumps(payload), content_type='application/json')
    assert r.status_code == 200
    body = r.get_json()
    assert body['json'] == {'score': 42}
    assert body['form'] == {}
    assert body['args'] == {}
    assert body['files'] == {}
    assert '42' in body['data']
from httpbin.core import app
client = app.test_client()

def test_get_on_post_endpoint_returns_405():
    r = client.get('/post')
    assert r.status_code == 405
from httpbin.core import app
client = app.test_client()

def test_post_empty_body_boundary_returns_200_with_empty_fields():
    r = client.post('/post', data=b'', content_type='')
    assert r.status_code == 200
    body = r.get_json()
    assert body['form'] == {}
    assert body['data'] == ''
    assert body['json'] is None
    assert body['args'] == {}
    assert body['files'] == {}
    for key in ('url', 'headers', 'origin'):
        assert key in body
from httpbin.core import app
client = app.test_client()

def test_post_with_query_args_and_form_data_reflects_both():
    r = client.post('/post?page=2', data={'item': 'book'}, content_type='application/x-www-form-urlencoded')
    assert r.status_code == 200
    body = r.get_json()
    assert body['args'] == {'page': '2'}
    assert body['form'] == {'item': 'book'}
    assert body['json'] is None
    assert body['data'] == ''
    assert body['files'] == {}
from httpbin.core import app
client = app.test_client()

def test_post_url_field_contains_post_path():
    r = client.post('/post', data={'x': '1'}, content_type='application/x-www-form-urlencoded')
    assert r.status_code == 200
    body = r.get_json()
    assert body['url'].endswith('/post')
    assert isinstance(body['headers'], dict)
    assert len(body['headers']) > 0
    assert 'Host' in body['headers']
    assert body['form'] == {'x': '1'}
