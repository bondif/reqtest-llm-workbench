from httpbin.core import app
client = app.test_client()
r = client.get('/get')
assert r.status_code == 200
assert r.headers.get('Access-Control-Allow-Origin') == '*'

from httpbin.core import app
client = app.test_client()
r = client.get('/status/400')
assert r.status_code == 400
assert r.headers.get('Access-Control-Allow-Origin') == '*'

from httpbin.core import app
client = app.test_client()
r = client.get('/status/100')
assert r.status_code == 100
assert r.headers.get('Access-Control-Allow-Origin') == '*'
