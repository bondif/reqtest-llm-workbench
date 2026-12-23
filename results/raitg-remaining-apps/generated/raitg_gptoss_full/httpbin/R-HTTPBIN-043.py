from httpbin.core import app
client = app.test_client()
r = client.get('/get')
assert r.status_code == 200
assert 'Content-Length' in r.headers
assert int(r.headers['Content-Length']) == len(r.data)

from httpbin.core import app
client = app.test_client()
r = client.get('/nonexistent')
assert r.status_code == 404
assert 'Content-Length' in r.headers
assert int(r.headers['Content-Length']) == len(r.data)

from httpbin.core import app
client = app.test_client()
# body length 0
r0 = client.post('/post', data='', content_type='application/json')
assert r0.status_code == 200
assert 'Content-Length' in r0.headers
assert int(r0.headers['Content-Length']) == len(r0.data)
# body length 1
r1 = client.post('/post', data='a', content_type='application/json')
assert r1.status_code == 200
assert 'Content-Length' in r1.headers
assert int(r1.headers['Content-Length']) == len(r1.data)
