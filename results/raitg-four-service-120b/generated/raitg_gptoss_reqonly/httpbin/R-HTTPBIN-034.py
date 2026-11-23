from httpbin.core import app
client = app.test_client()
headers = {"X-Forwarded-For": "203.0.113.5"}
resp = client.get('/get', headers=headers)
assert resp.status_code == 200
payload = resp.get_json()
assert 'origin' in payload
assert payload['origin'] == '203.0.113.5'

from httpbin.core import app
client = app.test_client()
# request without header
r1 = client.get('/get')
assert r1.status_code == 200
j1 = r1.get_json()
assert 'origin' in j1
assert j1['origin'] == '127.0.0.1'
# request with empty header value
r2 = client.get('/get', headers={'X-Forwarded-For': ''})
assert r2.status_code == 200
j2 = r2.get_json()
assert 'origin' in j2
assert j2['origin'] == '127.0.0.1'

from httpbin.core import app
client = app.test_client()
for ip in ('0.0.0.0', '255.255.255.255'):
    resp = client.get('/get', headers={'X-Forwarded-For': ip})
    assert resp.status_code == 200
    data = resp.get_json()
    assert 'origin' in data
    assert data['origin'] == ip
