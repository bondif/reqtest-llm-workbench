from httpbin.core import app
client = app.test_client()
r = client.get('/status/200')
assert r.status_code == 200
assert r.data == b''

from httpbin.core import app
client = app.test_client()
r = client.get('/status/xyz')
assert r.status_code == 400
assert b'Invalid status code' in r.data

from httpbin.core import app
client = app.test_client()
for code in (100, 599):
    r = client.get(f'/status/{code}')
    assert r.status_code == code
    assert r.data == b''
