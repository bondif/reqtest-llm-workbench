from httpbin.core import app
client = app.test_client()
resp = client.get('/cookies')
assert resp.status_code == 200
data = resp.get_json()
assert data == {"cookies": {}}

from httpbin.core import app
client = app.test_client()
resp = client.post('/cookies')
assert resp.status_code == 405
data = resp.get_json()
assert "message" in data
assert data["message"] == "The method is not allowed for the requested URL."

from httpbin.core import app
client = app.test_client()
client.set_cookie('localhost', 'empty', '')
resp = client.get('/cookies')
assert resp.status_code == 200
data = resp.get_json()
assert data == {"cookies": {"empty": ""}}
