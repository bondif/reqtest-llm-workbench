from httpbin.core import app
client = app.test_client()
payload = {"foo":"bar"}
r = client.patch('/patch', json=payload)
assert r.status_code == 200
resp = r.get_json()
assert resp['json'] == payload
assert resp['data'] == '{"foo":"bar"}'
assert resp['url'].endswith('/patch')
assert resp['headers']['Content-Type'] == 'application/json'
assert resp['origin'] != ''

from httpbin.core import app
client = app.test_client()
r = client.patch('/patch', data='not json', headers={'Content-Type':'application/json'})
assert r.status_code == 200
resp = r.get_json()
assert resp['json'] is None
assert resp['data'] == 'not json'

from httpbin.core import app
client = app.test_client()
r = client.patch('/patch')
assert r.status_code == 200
resp = r.get_json()
assert resp['data'] == ''
assert resp['json'] is None
