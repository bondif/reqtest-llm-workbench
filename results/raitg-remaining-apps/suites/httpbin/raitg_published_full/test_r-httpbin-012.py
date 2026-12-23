from httpbin.core import app

def test_headers_echoes_custom_header_exactly():
    client = app.test_client()
    r = client.get('/headers', headers={'X-Test-Header': 'hello-world'})
    assert r.status_code == 200
    data = r.get_json()
    assert 'headers' in data
    assert data['headers']['X-Test-Header'] == 'hello-world'
from httpbin.core import app

def test_headers_echoes_multiple_custom_headers():
    client = app.test_client()
    r = client.get('/headers', headers={'X-Alpha': 'aaa', 'X-Beta': 'bbb'})
    assert r.status_code == 200
    data = r.get_json()
    assert data['headers']['X-Alpha'] == 'aaa'
    assert data['headers']['X-Beta'] == 'bbb'
from httpbin.core import app

def test_headers_response_content_type_is_json():
    client = app.test_client()
    r = client.get('/headers')
    assert r.status_code == 200
    ct = r.headers.get('Content-Type', '')
    assert ct.startswith('application/json')
from httpbin.core import app

def test_headers_host_header_always_present():
    client = app.test_client()
    r = client.get('/headers')
    assert r.status_code == 200
    data = r.get_json()
    assert 'headers' in data
    assert 'Host' in data['headers']
    assert data['headers']['Host'] == 'localhost'
from httpbin.core import app

def test_headers_response_has_exactly_headers_key():
    client = app.test_client()
    r = client.get('/headers')
    assert r.status_code == 200
    data = r.get_json()
    assert list(data.keys()) == ['headers']
    assert isinstance(data['headers'], dict)
from httpbin.core import app

def test_headers_post_method_not_allowed():
    client = app.test_client()
    r = client.post('/headers')
    assert r.status_code == 405
from httpbin.core import app

def test_headers_put_method_not_allowed():
    client = app.test_client()
    r = client.put('/headers')
    assert r.status_code == 405
from httpbin.core import app

def test_headers_single_char_header_name_and_value():
    client = app.test_client()
    r = client.get('/headers', headers={'X-A': 'z'})
    assert r.status_code == 200
    data = r.get_json()
    assert data['headers']['X-A'] == 'z'
    assert len(data['headers']['X-A']) == 1
from httpbin.core import app

def test_headers_header_value_not_mutated():
    client = app.test_client()
    r = client.get('/headers', headers={'X-Exact-Value': 'abc123XYZ'})
    assert r.status_code == 200
    data = r.get_json()
    assert data['headers']['X-Exact-Value'] == 'abc123XYZ'
    assert data['headers']['X-Exact-Value'] != 'abc123xy'
    assert data['headers']['X-Exact-Value'] != 'ABC123XYZ'
from httpbin.core import app

def test_headers_custom_header_not_present_when_not_sent():
    client = app.test_client()
    r = client.get('/headers')
    assert r.status_code == 200
    data = r.get_json()
    assert 'X-Should-Not-Exist' not in data['headers']
from httpbin.core import app

def test_headers_two_different_custom_headers_are_independent():
    client = app.test_client()
    r = client.get('/headers', headers={'X-First': 'one', 'X-Second': 'two'})
    assert r.status_code == 200
    data = r.get_json()
    assert data['headers']['X-First'] == 'one'
    assert data['headers']['X-Second'] == 'two'
    assert data['headers']['X-First'] != 'two'
    assert data['headers']['X-Second'] != 'one'
