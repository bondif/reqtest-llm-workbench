from httpbin.core import app
client = app.test_client()

def test_cors_preflight_options_get_endpoint_returns_200_with_allow_methods():
    r = client.options('/get', headers={'Origin': 'http://example.com', 'Access-Control-Request-Method': 'GET'})
    assert r.status_code == 200, f'Expected 200, got {r.status_code}'
    allow_methods = r.headers.get('Access-Control-Allow-Methods')
    assert allow_methods is not None, 'Access-Control-Allow-Methods header missing'
    assert len(allow_methods) > 0, 'Access-Control-Allow-Methods header is empty'
from httpbin.core import app
client = app.test_client()

def test_cors_preflight_options_returns_access_control_allow_headers():
    r = client.options('/post', headers={'Origin': 'http://example.com', 'Access-Control-Request-Method': 'POST', 'Access-Control-Request-Headers': 'Content-Type'})
    assert r.status_code == 200, f'Expected 200, got {r.status_code}'
    allow_headers = r.headers.get('Access-Control-Allow-Headers')
    assert allow_headers is not None, 'Access-Control-Allow-Headers header missing'
    assert len(allow_headers) > 0, 'Access-Control-Allow-Headers header is empty'
from httpbin.core import app
client = app.test_client()

def test_cors_preflight_options_nonexistent_path_returns_4xx():
    r = client.options('/nonexistent_endpoint_xyz_r039', headers={'Origin': 'http://example.com', 'Access-Control-Request-Method': 'GET'})
    assert r.status_code >= 400, f'Expected 4xx, got {r.status_code}'
    assert r.status_code < 500, f'Expected 4xx not 5xx, got {r.status_code}'
    assert r.status_code == 404, f'Expected 404 for unknown path, got {r.status_code}'
from httpbin.core import app
client = app.test_client()

def test_cors_preflight_options_with_origin_sets_allow_origin_header():
    r_with = client.options('/get', headers={'Origin': 'http://example.com', 'Access-Control-Request-Method': 'GET'})
    assert r_with.status_code == 200, f'With Origin: expected 200, got {r_with.status_code}'
    allow_origin = r_with.headers.get('Access-Control-Allow-Origin')
    assert allow_origin is not None, 'Access-Control-Allow-Origin missing when Origin sent'
    assert len(allow_origin) > 0, 'Access-Control-Allow-Origin is empty'
    r_without = client.options('/get')
    assert r_without.status_code < 500, f'Without Origin: unexpected 5xx {r_without.status_code}'
    assert r_without.status_code == 200, f'Without Origin: expected 200, got {r_without.status_code}'
from httpbin.core import app
client = app.test_client()

def test_cors_preflight_options_allow_methods_contains_expected_verbs():
    r = client.options('/get', headers={'Origin': 'http://example.com', 'Access-Control-Request-Method': 'GET'})
    assert r.status_code == 200, f'Expected 200, got {r.status_code}'
    allow_methods = r.headers.get('Access-Control-Allow-Methods', '')
    assert allow_methods != '', 'Access-Control-Allow-Methods must not be empty'
    methods_upper = allow_methods.upper()
    assert 'GET' in methods_upper, f'GET not found in Access-Control-Allow-Methods: {allow_methods}'
from httpbin.core import app
client = app.test_client()

def test_cors_preflight_options_multiple_endpoints_all_return_200():
    endpoints = ['/get', '/post', '/put', '/delete', '/headers']
    for path in endpoints:
        r = client.options(path, headers={'Origin': 'http://example.com', 'Access-Control-Request-Method': 'GET'})
        assert r.status_code == 200, f'Path {path}: expected 200, got {r.status_code}'
        allow_methods = r.headers.get('Access-Control-Allow-Methods')
        assert allow_methods is not None, f'Path {path}: Access-Control-Allow-Methods missing'
        assert len(allow_methods) > 0, f'Path {path}: Access-Control-Allow-Methods empty'
from httpbin.core import app
client = app.test_client()

def test_cors_preflight_options_status_not_5xx():
    r = client.options('/get', headers={'Origin': 'http://example.com', 'Access-Control-Request-Method': 'GET'})
    assert r.status_code == 200, f'Expected exactly 200, got {r.status_code}'
    assert r.status_code != 201, 'Status must not be 201'
    assert r.status_code != 204, 'Status must not be 204'
    assert r.status_code < 500, f'Must not be 5xx, got {r.status_code}'
    assert r.status_code < 400, f'Must not be 4xx, got {r.status_code}'
