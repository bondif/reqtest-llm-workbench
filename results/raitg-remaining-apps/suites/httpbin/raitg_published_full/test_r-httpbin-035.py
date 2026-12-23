from httpbin.core import app
client = app.test_client()

def test_get_returns_application_json_content_type():
    r = client.get('/get')
    assert r.status_code == 200
    ct = r.headers.get('Content-Type', '')
    assert ct.startswith('application/json'), f'Expected application/json, got {ct}'
    data = r.get_json()
    assert data is not None
    assert 'url' in data
    assert 'args' in data
    assert 'headers' in data
    assert 'origin' in data
from httpbin.core import app
client = app.test_client()

def test_post_returns_application_json_content_type():
    r = client.post('/post', data=b'{"key": "value"}', content_type='application/json')
    assert r.status_code == 200
    ct = r.headers.get('Content-Type', '')
    assert ct.startswith('application/json'), f'Expected application/json, got {ct}'
    data = r.get_json()
    assert data is not None
    assert 'url' in data
    assert 'args' in data
    assert 'form' in data
    assert 'data' in data
    assert 'origin' in data
    assert 'headers' in data
    assert 'files' in data
    assert 'json' in data
from httpbin.core import app
client = app.test_client()

def test_put_returns_application_json_content_type():
    r = client.put('/put')
    assert r.status_code == 200
    ct = r.headers.get('Content-Type', '')
    assert ct.startswith('application/json'), f'Expected application/json, got {ct}'
    data = r.get_json()
    assert data is not None
    assert 'url' in data
    assert 'args' in data
    assert 'headers' in data
from httpbin.core import app
client = app.test_client()

def test_patch_returns_application_json_content_type():
    r = client.patch('/patch')
    assert r.status_code == 200
    ct = r.headers.get('Content-Type', '')
    assert ct.startswith('application/json'), f'Expected application/json, got {ct}'
    data = r.get_json()
    assert data is not None
    assert 'url' in data
    assert 'args' in data
    assert 'headers' in data
from httpbin.core import app
client = app.test_client()

def test_delete_returns_application_json_content_type():
    r = client.delete('/delete')
    assert r.status_code == 200
    ct = r.headers.get('Content-Type', '')
    assert ct.startswith('application/json'), f'Expected application/json, got {ct}'
    data = r.get_json()
    assert data is not None
    assert 'url' in data
    assert 'args' in data
    assert 'headers' in data
from httpbin.core import app
client = app.test_client()

def test_wrong_method_on_get_endpoint_returns_405_not_json_echo():
    r = client.post('/get')
    assert r.status_code == 405, f'Expected 405, got {r.status_code}'
    assert r.status_code != 200
from httpbin.core import app
client = app.test_client()

def test_wrong_method_on_post_endpoint_returns_405():
    r = client.get('/post')
    assert r.status_code == 405, f'Expected 405, got {r.status_code}'
    assert r.status_code != 200
    r2 = client.put('/post')
    assert r2.status_code == 405, f'Expected 405 for PUT /post, got {r2.status_code}'
from httpbin.core import app
client = app.test_client()

def test_content_type_exact_mime_type_not_text_html():
    endpoints = [('GET', '/get'), ('POST', '/post'), ('PUT', '/put'), ('PATCH', '/patch'), ('DELETE', '/delete')]
    for method, path in endpoints:
        r = client.open(path, method=method)
        ct = r.headers.get('Content-Type', '')
        assert 'application/json' in ct, f'{method} {path}: expected application/json in CT, got {ct}'
        assert 'text/html' not in ct, f'{method} {path}: unexpected text/html in CT'
        assert 'text/plain' not in ct, f'{method} {path}: unexpected text/plain in CT'
        assert r.status_code == 200, f'{method} {path}: expected 200, got {r.status_code}'
from httpbin.core import app
client = app.test_client()

def test_get_response_body_is_parseable_json_with_exact_keys():
    r = client.get('/get')
    assert r.status_code == 200
    data = r.get_json()
    assert data is not None, 'Response body must be valid JSON'
    expected_keys = {'url', 'args', 'headers', 'origin'}
    actual_keys = set(data.keys())
    assert actual_keys == expected_keys, f'Expected keys {expected_keys}, got {actual_keys}'
from httpbin.core import app
client = app.test_client()

def test_post_response_body_is_parseable_json_with_exact_keys():
    r = client.post('/post')
    assert r.status_code == 200
    data = r.get_json()
    assert data is not None, 'Response body must be valid JSON'
    expected_keys = {'url', 'args', 'form', 'data', 'origin', 'headers', 'files', 'json'}
    actual_keys = set(data.keys())
    assert actual_keys == expected_keys, f'Expected keys {expected_keys}, got {actual_keys}'
from httpbin.core import app
client = app.test_client()

def test_all_echo_endpoints_return_200_not_4xx_or_5xx():
    cases = [('GET', '/get'), ('POST', '/post'), ('PUT', '/put'), ('PATCH', '/patch'), ('DELETE', '/delete')]
    for method, path in cases:
        r = client.open(path, method=method)
        assert r.status_code == 200, f'{method} {path} returned {r.status_code}, expected 200'
        assert r.status_code != 400
        assert r.status_code != 404
        assert r.status_code != 500
from httpbin.core import app
client = app.test_client()

def test_get_with_query_params_still_returns_application_json():
    r = client.get('/get?foo=bar&baz=qux')
    assert r.status_code == 200
    ct = r.headers.get('Content-Type', '')
    assert ct.startswith('application/json'), f'Expected application/json, got {ct}'
    data = r.get_json()
    assert data is not None
    assert data['args']['foo'] == 'bar'
    assert data['args']['baz'] == 'qux'
from httpbin.core import app
client = app.test_client()

def test_delete_wrong_method_put_returns_405():
    r_get = client.get('/delete')
    assert r_get.status_code == 405, f'Expected 405 for GET /delete, got {r_get.status_code}'
    assert r_get.status_code != 200
    r_post = client.post('/delete')
    assert r_post.status_code == 405, f'Expected 405 for POST /delete, got {r_post.status_code}'
    assert r_post.status_code != 200
