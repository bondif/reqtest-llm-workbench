from httpbin.core import app
client = app.test_client()
headers = {'X-Forwarded-For': '203.0.113.195'}
r = client.get('/get', headers=headers)
assert r.status_code == 200
data = r.get_json()
assert data['origin'] == '203.0.113.195'
assert data['headers']['X-Forwarded-For'] == '203.0.113.195'

from httpbin.core import app
client = app.test_client()
r = client.post('/get')
assert r.status_code == 405
assert r.data.decode() == 'The method is not allowed for the requested URL.\n'

from httpbin.core import app
client = app.test_client()
headers = {'X-Forwarded-For': ''}
r = client.get('/get', headers=headers)
assert r.status_code == 200
data = r.get_json()
assert data['origin'] == ''
