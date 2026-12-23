from httpbin.core import app
client = app.test_client()
client.set_cookie('localhost', 'foo', 'bar')
resp = client.get('/cookies')
assert resp.status_code == 200
assert resp.get_json() == {"cookies": {"foo": "bar"}}

from httpbin.core import app
client = app.test_client()
resp = client.get('/cookies')
assert resp.status_code == 200
assert resp.get_json() == {"cookies": {}}

from httpbin.core import app
client = app.test_client()
client.set_cookie('localhost', 'empty', '')
resp = client.get('/cookies')
assert resp.status_code == 200
assert resp.get_json() == {"cookies": {"empty": ""}}
