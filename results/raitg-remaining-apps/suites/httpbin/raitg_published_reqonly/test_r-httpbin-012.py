from httpbin.core import app
client = app.test_client()

def test_get_headers_echoes_custom_headers():
    r = client.get(
        '/headers',
        headers={
            'X-Test-Header': 'hello-world',
            'X-Client-Id': 'client-42'
        }
    )
    assert r.status_code == 200
    assert 'application/json' in r.content_type
    data = r.get_json()
    assert isinstance(data, dict)
    assert 'headers' in data
    hdrs = data['headers']
    assert isinstance(hdrs, dict)
    assert hdrs['X-Test-Header'] == 'hello-world'
    assert hdrs['X-Client-Id'] == 'client-42'


from httpbin.core import app
client = app.test_client()

def test_post_headers_returns_405():
    r = client.post('/headers', headers={'X-Test': 'value'})
    assert r.status_code == 405
    try:
        data = r.get_json()
        if data is not None:
            assert 'headers' not in data or data.get('headers') is None
    except Exception:
        pass


from httpbin.core import app
client = app.test_client()

def test_get_headers_boundary_single_char_and_long_value():
    r1 = client.get('/headers', headers={'X-A': 'Z'})
    assert r1.status_code == 200
    d1 = r1.get_json()
    assert 'headers' in d1
    assert d1['headers']['X-A'] == 'Z'
    assert len(d1['headers']['X-A']) == 1

    long_val = 'x' * 8192
    r2 = client.get('/headers', headers={'X-Long': long_val})
    assert r2.status_code == 200
    d2 = r2.get_json()
    assert 'headers' in d2
    assert d2['headers']['X-Long'] == long_val
    assert len(d2['headers']['X-Long']) == 8192


from httpbin.core import app
client = app.test_client()

def test_get_headers_host_header_always_present():
    r = client.get('/headers')
    assert r.status_code == 200
    data = r.get_json()
    assert 'headers' in data
    hdrs = data['headers']
    assert isinstance(hdrs, dict)
    assert len(hdrs) >= 1
    assert 'Host' in hdrs
    assert hdrs['Host'] != ''


from httpbin.core import app
client = app.test_client()

def test_get_headers_multiple_custom_headers_all_echoed():
    sent = {
        'X-Alpha': 'value-alpha',
        'X-Beta': 'value-beta',
        'X-Gamma': 'value-gamma'
    }
    r = client.get('/headers', headers=sent)
    assert r.status_code == 200
    data = r.get_json()
    assert 'headers' in data
    hdrs = data['headers']
    assert hdrs['X-Alpha'] == 'value-alpha'
    assert hdrs['X-Beta'] == 'value-beta'
    assert hdrs['X-Gamma'] == 'value-gamma'
    assert hdrs['X-Alpha'] != hdrs['X-Beta']
    assert hdrs['X-Beta'] != hdrs['X-Gamma']
