from httpbin.core import app
client = app.test_client()

def test_cors_preflight_options_standard_request():
    r = client.options('/get', headers={'Origin': 'http://example.com', 'Access-Control-Request-Method': 'GET', 'Access-Control-Request-Headers': 'Content-Type'})
    assert r.status_code == 200
    allow_methods = r.headers.get('Access-Control-Allow-Methods', '')
    assert allow_methods != ''
    assert 'GET' in allow_methods
    allow_headers = r.headers.get('Access-Control-Allow-Headers', '')
    assert allow_headers != ''
    assert 'Content-Type' in allow_headers
from httpbin.core import app
client = app.test_client()

def test_cors_preflight_options_no_cors_headers():
    r = client.options('/get')
    assert r.status_code == 200
    assert r.status_code != 400
    assert r.status_code != 500
    allow_methods = r.headers.get('Access-Control-Allow-Methods', '')
    allow_headers = r.headers.get('Access-Control-Allow-Headers', '')
    assert r.status_code == 200
    assert r.status_code < 500
    assert r.status_code < 400
from httpbin.core import app
client = app.test_client()

def test_cors_preflight_options_boundary_paths():
    cors_headers = {'Origin': 'http://example.com', 'Access-Control-Request-Method': 'GET', 'Access-Control-Request-Headers': 'X-Custom-Header'}
    r_root = client.options('/', headers=cors_headers)
    assert r_root.status_code == 200
    root_methods = r_root.headers.get('Access-Control-Allow-Methods', '')
    assert root_methods != ''
    assert 'GET' in root_methods
    root_hdrs = r_root.headers.get('Access-Control-Allow-Headers', '')
    assert root_hdrs != ''
    r_deep = client.options('/anything/a/b/c/d', headers=cors_headers)
    assert r_deep.status_code == 200
    deep_methods = r_deep.headers.get('Access-Control-Allow-Methods', '')
    assert deep_methods != ''
    assert 'GET' in deep_methods
    deep_hdrs = r_deep.headers.get('Access-Control-Allow-Headers', '')
    assert deep_hdrs != ''
from httpbin.core import app
client = app.test_client()

def test_cors_preflight_options_post_method_request():
    r = client.options('/post', headers={'Origin': 'http://example.com', 'Access-Control-Request-Method': 'POST', 'Access-Control-Request-Headers': 'Content-Type, Authorization'})
    assert r.status_code == 200
    assert r.status_code != 204
    allow_methods = r.headers.get('Access-Control-Allow-Methods', '')
    assert allow_methods != ''
    assert 'POST' in allow_methods
    allow_headers = r.headers.get('Access-Control-Allow-Headers', '')
    assert allow_headers != ''
    assert 'Content-Type' in allow_headers
    assert 'Authorization' in allow_headers
from httpbin.core import app
client = app.test_client()

def test_cors_preflight_options_delete_method_not_rejected():
    r = client.options('/delete', headers={'Origin': 'http://example.com', 'Access-Control-Request-Method': 'DELETE', 'Access-Control-Request-Headers': 'Content-Type'})
    assert r.status_code != 405
    assert r.status_code != 400
    assert r.status_code != 403
    assert r.status_code != 500
    assert r.status_code == 200
    allow_methods = r.headers.get('Access-Control-Allow-Methods', '')
    assert allow_methods != ''
