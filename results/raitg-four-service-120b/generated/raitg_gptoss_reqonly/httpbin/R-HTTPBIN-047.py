from httpbin.core import app
client = app.test_client()
resp = client.get('/cookies/set?a=1&b=2')
assert resp.status_code == 302
sc_headers = resp.headers.getlist('Set-Cookie')
assert len(sc_headers) == 2
cookies = set([h.split(';')[0] for h in sc_headers])
assert cookies == {'a=1', 'b=2'}

from httpbin.core import app
client = app.test_client()
resp = client.get('/cookies/set')
assert resp.status_code == 400
assert 'Set-Cookie' not in resp.headers

from httpbin.core import app
client = app.test_client()
resp = client.get('/cookies/set?single=xyz')
assert resp.status_code == 302
sc = resp.headers.getlist('Set-Cookie')
assert len(sc) == 1
assert sc[0].split(';')[0] == 'single=xyz'
