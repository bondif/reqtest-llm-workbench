from httpbin.core import app
client = app.test_client()

def test_env_headers_hidden_by_default():
    r = client.get('/headers', headers={
        'X-Varnish': 'abc123',
        'X-Forwarded-For': '1.2.3.4'
    })
    assert r.status_code == 200
    data = r.get_json()
    assert 'headers' in data
    hdrs = data['headers']
    assert isinstance(hdrs, dict)
    assert 'X-Varnish' not in hdrs
    assert 'X-Forwarded-For' not in hdrs
    assert 'x-varnish' not in [k.lower() for k in hdrs.keys()]
    assert 'x-forwarded-for' not in [k.lower() for k in hdrs.keys()]


from httpbin.core import app
client = app.test_client()

def test_env_headers_visible_with_show_env_1():
    r = client.get('/headers?show_env=1', headers={
        'X-Varnish': 'visible-value'
    })
    assert r.status_code == 200
    data = r.get_json()
    assert 'headers' in data
    hdrs = data['headers']
    lower_keys = [k.lower() for k in hdrs.keys()]
    assert 'x-varnish' in lower_keys
    matched = [v for k, v in hdrs.items() if k.lower() == 'x-varnish']
    assert len(matched) == 1
    assert matched[0] == 'visible-value'


from httpbin.core import app
client = app.test_client()

def test_env_headers_hidden_when_show_env_0():
    r = client.get('/headers?show_env=0', headers={
        'X-Varnish': 'boundary-value'
    })
    assert r.status_code == 200
    data = r.get_json()
    assert 'headers' in data
    hdrs = data['headers']
    lower_keys = [k.lower() for k in hdrs.keys()]
    # show_env=0 still puts 'show_env' in request.args, so headers are NOT hidden
    assert 'x-varnish' in lower_keys
    matched = [v for k, v in hdrs.items() if k.lower() == 'x-varnish']
    assert matched[0] == 'boundary-value'


from httpbin.core import app
from httpbin.helpers import ENV_HEADERS
client = app.test_client()

def test_all_env_headers_hidden_by_default():
    inject = {h: 'test-val' for h in ENV_HEADERS}
    r = client.get('/headers', headers=inject)
    assert r.status_code == 200
    data = r.get_json()
    assert 'headers' in data
    hdrs = data['headers']
    lower_keys = [k.lower() for k in hdrs.keys()]
    for env_hdr in ENV_HEADERS:
        assert env_hdr.lower() not in lower_keys, f"{env_hdr} should be hidden"


from httpbin.core import app
client = app.test_client()

def test_non_env_headers_always_present():
    r = client.get('/headers', headers={'X-Custom-Test': 'my-value-42'})
    assert r.status_code == 200
    data = r.get_json()
    assert 'headers' in data
    hdrs = data['headers']
    lower_keys = [k.lower() for k in hdrs.keys()]
    assert 'x-custom-test' in lower_keys
    matched = [v for k, v in hdrs.items() if k.lower() == 'x-custom-test']
    assert len(matched) == 1
    assert matched[0] == 'my-value-42'


from httpbin.core import app
client = app.test_client()

def test_show_env_absent_hides_x_request_id():
    r1 = client.get('/headers', headers={'X-Request-Id': 'req-abc'})
    assert r1.status_code == 200
    d1 = r1.get_json()
    assert 'headers' in d1
    lower1 = [k.lower() for k in d1['headers'].keys()]
    assert 'x-request-id' not in lower1

    r2 = client.get('/headers?show_env=1', headers={'X-Request-Id': 'req-abc'})
    assert r2.status_code == 200
    d2 = r2.get_json()
    assert 'headers' in d2
    lower2 = [k.lower() for k in d2['headers'].keys()]
    assert 'x-request-id' in lower2
    matched = [v for k, v in d2['headers'].items() if k.lower() == 'x-request-id']
    assert matched[0] == 'req-abc'


from httpbin.core import app
client = app.test_client()

def test_show_env_missing_entirely_hides_headers():
    r = client.get('/headers', headers={'X-Forwarded-Proto': 'https'})
    assert r.status_code == 200
    data = r.get_json()
    assert list(data.keys()) == ['headers']
    hdrs = data['headers']
    lower_keys = [k.lower() for k in hdrs.keys()]
    assert 'x-forwarded-proto' not in lower_keys
    assert 'x-forwarded-ssl' not in lower_keys
    assert 'x-varnish' not in lower_keys
    assert 'via' not in lower_keys


from httpbin.core import app
client = app.test_client()

def test_show_env_1_reveals_via_header():
    r = client.get('/headers?show_env=1', headers={'Via': '1.1 proxy.example.com'})
    assert r.status_code == 200
    data = r.get_json()
    assert 'headers' in data
    hdrs = data['headers']
    lower_keys = [k.lower() for k in hdrs.keys()]
    assert 'via' in lower_keys
    matched = [v for k, v in hdrs.items() if k.lower() == 'via']
    assert len(matched) == 1
    assert matched[0] == '1.1 proxy.example.com'
