from httpbin.core import app

def test_headers_single_custom_header_echoed_exactly():
    client = app.test_client()
    r = client.get('/headers', headers={'X-Test-Order': 'alpha'})
    assert r.status_code == 200
    data = r.get_json()
    assert data is not None
    assert 'headers' in data
    hdrs = data['headers']
    assert 'X-Test-Order' in hdrs
    assert hdrs['X-Test-Order'] == 'alpha'
from httpbin.core import app

def test_headers_two_distinct_custom_headers_both_echoed():
    client = app.test_client()
    r = client.get('/headers', headers={'X-First': 'one', 'X-Second': 'two'})
    assert r.status_code == 200
    data = r.get_json()
    assert data is not None
    assert 'headers' in data
    hdrs = data['headers']
    assert 'X-First' in hdrs
    assert hdrs['X-First'] == 'one'
    assert 'X-Second' in hdrs
    assert hdrs['X-Second'] == 'two'
from httpbin.core import app

def test_headers_absent_custom_header_not_in_response():
    client = app.test_client()
    r = client.get('/headers')
    assert r.status_code == 200
    data = r.get_json()
    assert data is not None
    assert 'headers' in data
    hdrs = data['headers']
    assert 'X-Nonexistent' not in hdrs
    assert isinstance(hdrs, dict)
from httpbin.core import app

def test_headers_boundary_exactly_one_custom_header_present():
    client = app.test_client()
    r = client.get('/headers', headers={'X-Boundary': 'boundary-val'})
    assert r.status_code == 200
    data = r.get_json()
    assert data is not None
    assert 'headers' in data
    hdrs = data['headers']
    assert 'X-Boundary' in hdrs
    assert hdrs['X-Boundary'] == 'boundary-val'
    assert 'X-Boundary-Extra' not in hdrs
from httpbin.core import app
from werkzeug.test import EnvironBuilder
from werkzeug.datastructures import Headers

def test_headers_duplicate_header_values_merged_with_comma():
    hdrs = Headers()
    hdrs.add('X-Seq', 'first')
    hdrs.add('X-Seq', 'second')
    builder = EnvironBuilder(method='GET', path='/headers', headers=hdrs)
    env = builder.get_environ()
    client = app.test_client()
    with app.test_request_context():
        pass
    r = client.open(builder)
    assert r.status_code == 200
    data = r.get_json()
    assert data is not None
    assert 'headers' in data
    hdrs_resp = data['headers']
    assert 'X-Seq' in hdrs_resp
    merged = hdrs_resp['X-Seq']
    assert 'first' in merged
    assert 'second' in merged
    assert merged.index('first') < merged.index('second')
from httpbin.core import app

def test_headers_empty_value_header_preserved():
    client = app.test_client()
    r = client.get('/headers', headers={'X-Empty': ''})
    assert r.status_code == 200
    data = r.get_json()
    assert data is not None
    assert 'headers' in data
    hdrs = data['headers']
    assert 'X-Empty' in hdrs
    assert hdrs['X-Empty'] == ''
from httpbin.core import app

def test_headers_response_status_is_exactly_200_not_201_or_204():
    client = app.test_client()
    r = client.get('/headers')
    assert r.status_code == 200
    assert r.status_code != 201
    assert r.status_code != 204
    data = r.get_json()
    assert data is not None
    assert 'headers' in data
    assert isinstance(data['headers'], dict)
from httpbin.core import app

def test_headers_three_custom_headers_all_preserved_with_correct_values():
    client = app.test_client()
    r = client.get('/headers', headers={'X-A': 'val-a', 'X-B': 'val-b', 'X-C': 'val-c'})
    assert r.status_code == 200
    data = r.get_json()
    assert data is not None
    assert 'headers' in data
    hdrs = data['headers']
    assert hdrs['X-A'] == 'val-a'
    assert hdrs['X-B'] == 'val-b'
    assert hdrs['X-C'] == 'val-c'
    assert hdrs['X-A'] != 'val-b'
    assert hdrs['X-B'] != 'val-a'
