from httpbin.core import app
client = app.test_client()
resp = client.get('/redirect/5', follow_redirects=True)
assert resp.status_code == 200
data = resp.get_json()
assert isinstance(data, dict)
assert data["url"] == "http://localhost/redirect/5"

from httpbin.core import app
client = app.test_client()
resp = client.get('/redirect/0')
assert resp.status_code == 400

from httpbin.core import app
client = app.test_client()
resp = client.get('/redirect/1', follow_redirects=True)
assert resp.status_code == 200
data = resp.get_json()
assert isinstance(data, dict)
assert data["url"] == "http://localhost/redirect/1"
