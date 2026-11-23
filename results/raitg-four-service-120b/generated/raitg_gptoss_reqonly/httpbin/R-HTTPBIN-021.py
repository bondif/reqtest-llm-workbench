from httpbin.core import app
client = app.test_client()
# First redirect
r0 = client.get('/redirect/3', follow_redirects=False)
assert r0.status_code == 302
assert r0.headers['Location'].endswith('/redirect/2')
# Second redirect
r1 = client.get(r0.headers['Location'], follow_redirects=False)
assert r1.status_code == 302
assert r1.headers['Location'].endswith('/redirect/1')
# Third redirect
r2 = client.get(r1.headers['Location'], follow_redirects=False)
assert r2.status_code == 302
assert r2.headers['Location'].endswith('/get')
# Final GET /get
r3 = client.get(r2.headers['Location'], follow_redirects=False)
assert r3.status_code == 200
assert r3.request.path == '/get'

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/0', follow_redirects=False)
assert r.status_code == 200
assert r.request.path == '/get'

from httpbin.core import app
client = app.test_client()
# Negative integer
r_neg = client.get('/redirect/-1')
assert r_neg.status_code == 404
assert b'Not Found' in r_neg.data
# Non‑numeric parameter
r_bad = client.get('/redirect/abc')
assert r_bad.status_code == 404
assert b'Not Found' in r_bad.data
