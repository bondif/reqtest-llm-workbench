from httpbin.core import app
client = app.test_client()
payload = {"hello": "world"}
resp = client.put('/put', json=payload)
assert resp.status_code == 200
js = resp.get_json()
assert isinstance(js, dict)
assert js.get('method') == 'PUT'
assert js.get('json') == payload

from httpbin.core import app
client = app.test_client()
resp = client.get('/put')
assert resp.status_code == 405

from httpbin.core import app
client = app.test_client()
resp = client.open('/put', method='put')
assert resp.status_code == 405
