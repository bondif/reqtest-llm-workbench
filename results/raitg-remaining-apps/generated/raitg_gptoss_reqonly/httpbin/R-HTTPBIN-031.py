from httpbin.core import app
client = app.test_client()
r = client.get('/cookies/set?foo=bar')
assert r.status_code == 200
assert r.get_json() == {"cookies": {"foo": "bar"}}
assert 'Set-Cookie' in r.headers
assert 'foo=bar' in r.headers.get('Set-Cookie', '')

from httpbin.core import app
client = app.test_client()
r = client.get('/cookies/set?=value')
assert r.status_code == 400

from httpbin.core import app
client = app.test_client()
r = client.get('/cookies/set?k=v')
assert r.status_code == 200
assert r.get_json() == {"cookies": {"k": "v"}}
assert 'Set-Cookie' in r.headers
assert 'k=v' in r.headers.get('Set-Cookie', '')
