from httpbin.core import app
client = app.test_client()
resp = client.get('/cookies/set/sessionid/abc123')
assert resp.status_code == 302
assert resp.headers.get('Location') == '/cookies'
set_cookie = resp.headers.get('Set-Cookie')
assert set_cookie is not None
assert set_cookie.startswith('sessionid=abc123')

from httpbin.core import app
client = app.test_client()
resp = client.get('/cookies/set/foo')
assert resp.status_code == 404

from httpbin.core import app
client = app.test_client()
name = 'a'
value = 'b'
resp = client.get(f'/cookies/set/{name}/{value}')
assert resp.status_code == 302
assert resp.headers.get('Location') == '/cookies'
sc = resp.headers.get('Set-Cookie')
assert sc is not None
assert sc.startswith(f'{name}={value}')
