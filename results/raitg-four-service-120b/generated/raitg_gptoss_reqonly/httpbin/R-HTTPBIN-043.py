from httpbin.core import app
client = app.test_client()
resp = client.get('/get')
assert resp.status_code == 200
body_len = len(resp.data)
header_len = int(resp.headers.get('Content-Length', -1))
assert header_len == body_len

from httpbin.core import app
client = app.test_client()
resp = client.post('/post', data='{"key": "value"', headers={'Content-Type': 'application/json'})
assert resp.status_code == 400
body_len = len(resp.data)
header_len = int(resp.headers.get('Content-Length', -1))
assert header_len == body_len
assert b'Invalid JSON' in resp.data

from httpbin.core import app
client = app.test_client()
# empty payload
resp0 = client.post('/post', data=b'', headers={'Content-Type': 'application/octet-stream'})
assert resp0.status_code == 200
assert int(resp0.headers.get('Content-Length', -1)) == len(resp0.data)
# single‑byte payload
resp1 = client.post('/post', data=b'a', headers={'Content-Type': 'application/octet-stream'})
assert resp1.status_code == 200
assert int(resp1.headers.get('Content-Length', -1)) == len(resp1.data)
