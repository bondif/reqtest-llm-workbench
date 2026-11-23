from httpbin.core import app
client = app.test_client()
origin = 'http://example.com'
resp = client.options('/', headers={
    'Origin': origin,
    'Access-Control-Request-Method': 'GET',
    'Access-Control-Request-Headers': 'X-Custom-Header'
})
assert resp.status_code == 200
assert resp.headers.get('Access-Control-Allow-Origin') == origin
allow_methods = resp.headers.get('Access-Control-Allow-Methods')
assert allow_methods is not None
assert 'GET' in [m.strip() for m in allow_methods.split(',')]
allow_headers = resp.headers.get('Access-Control-Allow-Headers')
assert allow_headers is not None
assert 'X-Custom-Header' in [h.strip() for h in allow_headers.split(',')]


from httpbin.core import app
client = app.test_client()
resp = client.options('/', headers={
    'Access-Control-Request-Method': 'POST',
    'Access-Control-Request-Headers': 'X-Another-Header'
})
assert resp.status_code == 400
assert 'Access-Control-Allow-Origin' not in resp.headers


from httpbin.core import app
client = app.test_client()
origin = 'http://example.org'
resp = client.options('/', headers={
    'Origin': origin,
    'Access-Control-Request-Method': 'OPTIONS',
    'Access-Control-Request-Headers': ''
})
assert resp.status_code == 200
allow_methods = resp.headers.get('Access-Control-Allow-Methods')
assert allow_methods is not None
methods = [m.strip() for m in allow_methods.split(',')]
assert 'OPTIONS' in methods
