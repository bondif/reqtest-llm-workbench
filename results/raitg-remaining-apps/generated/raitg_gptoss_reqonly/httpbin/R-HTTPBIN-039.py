from httpbin.core import app
client = app.test_client()
r = client.options('/', headers={'Access-Control-Request-Method': 'GET', 'Access-Control-Request-Headers': 'Content-Type, Authorization'})
assert r.status_code == 200
assert r.headers['Access-Control-Allow-Methods'] == 'GET, POST, PUT, DELETE, OPTIONS'
assert r.headers['Access-Control-Allow-Headers'] == 'Content-Type, Authorization'

from httpbin.core import app
client = app.test_client()
r = client.options('/nonexistent')
assert r.status_code == 404

from httpbin.core import app
client = app.test_client()
r = client.options('/')
assert r.status_code == 200
assert r.headers['Access-Control-Allow-Methods'] == 'GET, POST, PUT, DELETE, OPTIONS'
assert r.headers['Access-Control-Allow-Headers'] == 'Content-Type, Authorization'
