from httpbin.core import app
client = app.test_client()

def test_positive_two_custom_headers_echoed_in_order():
    r = client.get('/headers', headers={
        'X-First': 'alpha',
        'X-Second': 'beta'
    })
    assert r.status_code == 200
    data = r.get_json()
    assert isinstance(data, dict)
    assert 'headers' in data
    hdrs = data['headers']
    assert hdrs['X-First'] == 'alpha'
    assert hdrs['X-Second'] == 'beta'


from httpbin.core import app
client = app.test_client()

def test_negative_no_custom_headers_returns_only_standard_headers():
    r = client.get('/headers')
    assert r.status_code == 200
    data = r.get_json()
    assert isinstance(data, dict)
    assert 'headers' in data
    hdrs = data['headers']
    assert 'X-Custom-Order' not in hdrs
    assert b'X-Custom-Order' not in r.data


from httpbin.core import app
from werkzeug.datastructures import Headers
client = app.test_client()

def test_boundary_single_duplicate_header_values_order_preserved():
    h = Headers()
    h.add('X-Order', 'first')
    h.add('X-Order', 'second')
    r = client.get('/headers', headers=h)
    assert r.status_code == 200
    data = r.get_json()
    assert isinstance(data, dict)
    assert 'headers' in data
    hdrs = data['headers']
    assert 'X-Order' in hdrs
    combined = hdrs['X-Order']
    assert 'first' in combined
    assert 'second' in combined
    assert combined.index('first') < combined.index('second')


from httpbin.core import app
client = app.test_client()

def test_positive_three_ordered_headers_exact_values():
    r = client.get('/headers', headers={
        'X-A': 'one',
        'X-B': 'two',
        'X-C': 'three'
    })
    assert r.status_code == 200
    data = r.get_json()
    assert 'headers' in data
    hdrs = data['headers']
    assert hdrs['X-A'] == 'one'
    assert hdrs['X-B'] == 'two'
    assert hdrs['X-C'] == 'three'
    assert hdrs.get('X-D') is None


from httpbin.core import app
client = app.test_client()

def test_boundary_exactly_one_custom_header_echoed():
    r = client.get('/headers', headers={'X-Solo': 'solo-value'})
    assert r.status_code == 200
    data = r.get_json()
    assert 'headers' in data
    hdrs = data['headers']
    assert 'X-Solo' in hdrs
    val = hdrs['X-Solo']
    assert val == 'solo-value'
    assert val.count('solo-value') == 1
