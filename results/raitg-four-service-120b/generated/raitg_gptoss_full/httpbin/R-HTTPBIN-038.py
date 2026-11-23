from httpbin.core import app
client = app.test_client()
r = client.get('/get')
assert r.status_code == 200
assert r.headers.get('Access-Control-Allow-Origin') == '*'

from httpbin.core import app
client = app.test_client()
r = client.get('/nonexistent')
assert r.status_code == 404
assert r.headers.get('Access-Control-Allow-Origin') == '*'

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/1')
assert r.status_code == 302
assert r.headers.get('Access-Control-Allow-Origin') == '*'
