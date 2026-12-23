from httpbin.core import app
client = app.test_client()
client.set_cookie('localhost', 'foo', 'bar')
r = client.get('/cookies/delete?name=foo')
assert r.status_code == 302
assert r.headers['Location'] == '/cookies'
set_cookie = r.headers.get('Set-Cookie')
assert set_cookie is not None
assert 'foo=;' in set_cookie
assert 'Expires=Thu, 01 Jan 1970 00:00:00 GMT' in set_cookie

from httpbin.core import app
client = app.test_client()
r = client.get('/cookies/delete')
assert r.status_code == 400

from httpbin.core import app
client = app.test_client()
r = client.get('/cookies/delete?name=foo')
assert r.status_code == 302
assert r.headers['Location'] == '/cookies'
set_cookie = r.headers.get('Set-Cookie')
assert set_cookie is not None
assert 'foo=;' in set_cookie
assert 'Expires=Thu, 01 Jan 1970 00:00:00 GMT' in set_cookie
