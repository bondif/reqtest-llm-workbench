from httpbin.core import app
client = app.test_client()
body = '{"key":"value"}'
resp = client.post('/post', data=body, content_type='application/json')
assert resp.status_code == 200
js = resp.get_json()
assert js['json'] == {"key": "value"}
assert js['data'] == body
assert js['form'] == {}
assert js['files'] == {}

from httpbin.core import app
client = app.test_client()
resp = client.get('/post')
assert resp.status_code == 405

from httpbin.core import app
client = app.test_client()
resp = client.post('/post')
assert resp.status_code == 200
js = resp.get_json()
assert js['json'] is None
assert js['data'] == ''
assert js['form'] == {}
assert js['files'] == {}
