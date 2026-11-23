import app
client = app.test_client()
resp = client.get('/get', headers={'X-Forwarded-For': '203.0.113.5'})
assert resp.status_code == 200
payload = resp.get_json()
assert payload['origin'] == '203.0.113.5'

import app
client = app.test_client()
resp = client.get('/get')
assert resp.status_code == 200
payload = resp.get_json()
assert payload['origin'] == '127.0.0.1'

import app
client = app.test_client()
header_val = '198.51.100.1, 203.0.113.7'
resp = client.get('/get', headers={'X-Forwarded-For': header_val})
assert resp.status_code == 200
payload = resp.get_json()
assert payload['origin'] == header_val
