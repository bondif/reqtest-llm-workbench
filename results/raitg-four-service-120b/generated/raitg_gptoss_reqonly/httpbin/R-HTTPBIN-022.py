from httpbin.core import app
client = app.test_client()
resp = client.get('/redirect/1')
assert resp.status_code == 302
assert resp.headers.get('Location') == '/get'
resp2 = client.get(resp.headers['Location'])
assert resp2.status_code == 200
data = resp2.get_json()
assert data['url'].endswith('/get')

from httpbin.core import app
client = app.test_client()
resp = client.get('/redirect/abc')
assert resp.status_code == 404
assert b'Not Found' in resp.data

from httpbin.core import app
client = app.test_client()
r1 = client.get('/redirect/2')
assert r1.status_code == 302
assert r1.headers.get('Location') == '/redirect/1'
r2 = client.get(r1.headers['Location'])
assert r2.status_code == 302
assert r2.headers.get('Location') == '/get'
r3 = client.get(r2.headers['Location'])
assert r3.status_code == 200
data = r3.get_json()
assert data['url'].endswith('/get')
