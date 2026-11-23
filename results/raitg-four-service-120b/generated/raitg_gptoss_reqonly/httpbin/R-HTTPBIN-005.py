from httpbin.core import app
client = app.test_client()
resp = client.post('/post', json={"foo":"bar"})
assert resp.status_code == 200
assert resp.is_json
assert resp.get_json()["json"] == {"foo":"bar"}

from httpbin.core import app
client = app.test_client()
resp = client.get('/post')
assert resp.status_code == 405
assert resp.headers.get('Allow') == 'POST'

from httpbin.core import app
client = app.test_client()
resp = client.head('/post')
assert resp.status_code == 405
assert resp.data == b''
