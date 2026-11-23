from app import app
client = app.test_client()
resp = client.get('/cookies/set?a=1&b=2')
assert resp.status_code == 302
set_cookies = resp.headers.getlist('Set-Cookie')
assert len(set_cookies) == 2
assert any(c.startswith('a=1') for c in set_cookies)
assert any(c.startswith('b=2') for c in set_cookies)

from app import app
client = app.test_client()
resp = client.get('/cookies/set')
assert resp.status_code == 302
assert resp.headers.getlist('Set-Cookie') == []

from app import app
client = app.test_client()
resp = client.get('/cookies/set?single=val')
assert resp.status_code == 302
set_cookies = resp.headers.getlist('Set-Cookie')
assert len(set_cookies) == 1
assert set_cookies[0].startswith('single=val')
