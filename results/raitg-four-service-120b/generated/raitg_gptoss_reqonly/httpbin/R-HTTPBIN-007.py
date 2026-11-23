from httpbin.core import app
client = app.test_client()
resp = client.put('/put', json={"foo": "bar"})
assert resp.status_code == 200
js = resp.get_json()
assert js['method'] == 'PUT'
assert js['json'] == {"foo": "bar"}
assert js['url'].endswith('/put')

from httpbin.core import app
client = app.test_client()
resp = client.get('/put')
assert resp.status_code == 405
assert b"Method Not Allowed" in resp.data
allow = resp.headers.get('Allow', '')
assert 'PUT' in allow

from httpbin.core import app
client = app.test_client()
resp = client.head('/put')
assert resp.status_code == 405
assert resp.data == b''
allow = resp.headers.get('Allow', '')
assert 'PUT' in allow
