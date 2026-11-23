from httpbin.core import app
client = app.test_client()
resp = client.post('/redirect-to?url=/get', follow_redirects=True)
assert resp.status_code == 200
data = resp.get_json()
assert data['url'] == 'http://localhost/get'

from httpbin.core import app
client = app.test_client()
resp = client.post('/redirect-to', follow_redirects=False)
assert resp.status_code == 404
json_body = resp.get_json()
assert isinstance(json_body, dict)
assert 'message' in json_body
assert json_body['message'] != ''

from httpbin.core import app
client = app.test_client()
resp = client.post('/redirect-to?url=/post&status_code=307', follow_redirects=True)
assert resp.status_code == 200
data = resp.get_json()
assert data['url'] == 'http://localhost/post'
assert data['method'] == 'POST'
