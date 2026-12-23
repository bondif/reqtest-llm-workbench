from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/1')
assert r.status_code == 200
data = r.get_json()
assert isinstance(data, dict)
assert 'url' in data
assert data['url'].endswith('/get')

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/-1')
assert r.status_code == 400
data = r.get_json()
assert isinstance(data, dict)
assert data.get('message') == 'Redirect count must be positive'

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/0')
assert r.status_code == 400
data = r.get_json()
assert isinstance(data, dict)
assert data.get('message') == 'Redirect count must be positive'
