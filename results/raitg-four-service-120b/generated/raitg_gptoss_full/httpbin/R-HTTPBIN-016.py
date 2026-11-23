from httpbin.core import app
client = app.test_client()
resp = client.get('/status/200')
assert resp.status_code == 200
assert resp.data == b''

from httpbin.core import app
client = app.test_client()
resp = client.get('/status/200,301,404')
assert resp.status_code in (200, 301, 404)
if resp.status_code == 301:
    assert resp.headers.get('Location') == '/redirect/1'
else:
    # non‑redirect responses have no Location header
    assert 'Location' not in resp.headers

from httpbin.core import app
client = app.test_client()
resp = client.get('/status/abc')
assert resp.status_code == 400
assert b'Invalid status code' in resp.data

from httpbin.core import app
client = app.test_client()
resp = client.get('/status/')
assert resp.status_code == 400
assert b'Invalid status code' in resp.data
