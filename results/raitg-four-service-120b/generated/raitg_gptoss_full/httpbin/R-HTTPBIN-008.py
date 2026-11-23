from httpbin.core import app
import json
client = app.test_client()
payload = {"foo": "bar", "num": 123}
resp = client.patch('/patch', json=payload)
assert resp.status_code == 200
j = resp.get_json()
assert j['json'] == payload
assert j['data'] == json.dumps(payload)


from httpbin.core import app
client = app.test_client()
bad = '{"foo":'  # malformed JSON
resp = client.patch('/patch', data=bad, content_type='application/json')
assert resp.status_code == 200
j = resp.get_json()
assert j['json'] is None
assert j['data'] == bad


from httpbin.core import app
client = app.test_client()
resp = client.patch('/patch')
assert resp.status_code == 200
j = resp.get_json()
assert j['json'] is None
assert j['data'] == ''
