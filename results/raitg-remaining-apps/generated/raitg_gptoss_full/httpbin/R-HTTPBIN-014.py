from httpbin.core import app
client = app.test_client()
r = client.get('/status/200')
assert r.status_code == 200
assert r.data == b''

from httpbin.core import app
client = app.test_client()
r = client.get('/status/abc')
assert r.status_code == 400
assert b"Invalid status code" in r.data

from httpbin.core import app
client = app.test_client()
r100 = client.get('/status/100')
assert r100.status_code == 100
assert r100.data == b''
r599 = client.get('/status/599')
assert r599.status_code == 599
assert r599.data == b''
