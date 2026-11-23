from httpbin.core import app
client = app.test_client()
payload = {"key": "value", "num": 123}
r = client.put('/put', json=payload)
assert r.status_code == 200
j = r.get_json()
assert j['url'].endswith('/put')
assert j['args'] == {}
assert j['json'] == payload
assert j['data'] == ''
assert isinstance(j['headers'], dict)
assert 'Content-Type' in j['headers']
assert 'application/json' in j['headers']['Content-Type']

from httpbin.core import app
client = app.test_client()
r = client.get('/put')
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
r = client.put('/put')
assert r.status_code == 200
j = r.get_json()
assert j['json'] is None
assert j['data'] == ''
assert j['form'] == {}
assert j['files'] == {}
