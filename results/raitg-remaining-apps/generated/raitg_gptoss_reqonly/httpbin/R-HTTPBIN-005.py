from httpbin.core import app
client = app.test_client()
r = client.post('/post')
assert r.status_code == 200
assert r.get_json()['data'] == ''

from httpbin.core import app
client = app.test_client()
r = client.get('/post')
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
r = client.open('/post', method='post')
assert r.status_code == 405
