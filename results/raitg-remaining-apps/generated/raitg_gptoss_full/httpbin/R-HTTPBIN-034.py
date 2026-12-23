from httpbin.core import app
client = app.test_client()
headers = {'X-Forwarded-For': '1.2.3.4'}
r = client.get('/get', headers=headers)
assert r.status_code == 200
data = r.get_json()
assert data['origin'] == '1.2.3.4'

from httpbin.core import app
client = app.test_client()
headers = {'X-Forwarded-For': '5.6.7.8'}
r = client.get('/get', headers=headers)
assert r.status_code == 200
data = r.get_json()
assert data['origin'] != '127.0.0.1'

from httpbin.core import app
client = app.test_client()
headers = {'X-Forwarded-For': ''}
r = client.get('/get', headers=headers)
assert r.status_code == 200
data = r.get_json()
assert data['origin'] == ''
