from httpbin.core import app as _app
import json as _json

def test_delete_plain_returns_200_and_required_fields():
    client = _app.test_client()
    r = client.delete('/delete')
    assert r.status_code == 200
    body = _json.loads(r.data)
    for key in ('url', 'args', 'headers', 'form', 'data', 'files', 'json', 'origin'):
        assert key in body, f'Missing key: {key}'
    assert body['args'] == {}
    assert body['form'] == {}
    assert body['json'] is None
    assert body['files'] == {}
    assert isinstance(body['headers'], dict)
    assert body['url'].endswith('/delete')
from httpbin.core import app as _app
import json as _json

def test_delete_with_query_params_and_json_body_reflected():
    client = _app.test_client()
    payload = _json.dumps({'key': 'value'})
    r = client.delete('/delete?foo=bar', data=payload, content_type='application/json')
    assert r.status_code == 200
    body = _json.loads(r.data)
    assert body['args'] == {'foo': 'bar'}
    assert body['json'] == {'key': 'value'}
    assert 'key' in body['data']
    assert body['form'] == {}
    assert body['files'] == {}
from httpbin.core import app as _app

def test_delete_wrong_method_post_returns_405():
    client = _app.test_client()
    r = client.post('/delete')
    assert r.status_code == 405
    assert r.status_code != 200
from httpbin.core import app as _app
import json as _json

def test_delete_empty_body_all_fields_present_and_empty():
    client = _app.test_client()
    r = client.delete('/delete', data=b'', content_type='application/octet-stream')
    assert r.status_code == 200
    body = _json.loads(r.data)
    required_keys = {'url', 'args', 'headers', 'form', 'data', 'files', 'json', 'origin'}
    assert set(body.keys()) >= required_keys
    assert body['args'] == {}
    assert body['form'] == {}
    assert body['files'] == {}
    assert body['json'] is None
    assert body['data'] == ''
    assert isinstance(body['url'], str)
    assert body['url'] != ''
from httpbin.core import app as _app
import json as _json

def test_delete_custom_headers_and_multiple_query_params_reflected():
    client = _app.test_client()
    r = client.delete('/delete?a=1&b=2', headers={'X-Custom-Header': 'test-value'})
    assert r.status_code == 200
    body = _json.loads(r.data)
    assert body['args'] == {'a': '1', 'b': '2'}
    assert body['args']['a'] == '1'
    assert body['args']['b'] == '2'
    hdrs = {k.lower(): v for k, v in body['headers'].items()}
    assert hdrs.get('x-custom-header') == 'test-value'
    assert body['json'] is None
    assert body['form'] == {}
from httpbin.core import app as _app
import json as _json

def test_delete_form_data_reflected_in_form_field():
    client = _app.test_client()
    r = client.delete('/delete', data={'field': 'hello'}, content_type='application/x-www-form-urlencoded')
    assert r.status_code == 200
    body = _json.loads(r.data)
    assert body['form'] == {'field': 'hello'}
    assert body['form']['field'] == 'hello'
    assert body['json'] is None
    assert body['data'] == ''
    assert body['args'] == {}
