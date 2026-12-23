from httpbin.core import app
client = app.test_client()
r = client.delete('/delete')
assert r.status_code == 200
data = r.get_json()
assert data['url'] == 'http://localhost/delete'

from httpbin.core import app
client = app.test_client()
r = client.get('/delete')
assert r.status_code == 405
data = r.get_json()
assert data['message'] == 'Method Not Allowed'

from httpbin.core import app
client = app.test_client()
r = client.open('/delete', method='delete')
assert r.status_code == 405
data = r.get_json()
assert data['message'] == 'Method Not Allowed'
