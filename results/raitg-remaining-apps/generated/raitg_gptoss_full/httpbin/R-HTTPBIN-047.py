from httpbin.core import app
client = app.test_client()
r = client.get('/cookies/set?a=1&b=2')
assert r.status_code == 302
assert r.headers['Location'] == '/cookies'
set_cookies = r.headers.getlist('Set-Cookie')
assert len(set_cookies) == 2
assert any('a=1' in sc for sc in set_cookies)
assert any('b=2' in sc for sc in set_cookies)

from httpbin.core import app
client = app.test_client()
r = client.get('/cookies/set')
assert r.status_code == 302
set_cookies = r.headers.getlist('Set-Cookie')
assert len(set_cookies) == 0

from httpbin.core import app
client = app.test_client()
r = client.get('/cookies/set?x=123')
assert r.status_code == 302
set_cookies = r.headers.getlist('Set-Cookie')
assert len(set_cookies) == 1
assert 'x=123' in set_cookies[0]
