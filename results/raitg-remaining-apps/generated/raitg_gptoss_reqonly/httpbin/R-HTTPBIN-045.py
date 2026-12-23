from httpbin.core import app
client = app.test_client()
r = client.get('/status/404')
assert r.status_code == 404
assert r.data.decode() == "404 Not Found"

from httpbin.core import app
client = app.test_client()
r = client.get('/status/200')
assert r.status_code == 200
assert r.data.decode() == ""

from httpbin.core import app
client = app.test_client()
r = client.get('/status/400')
assert r.status_code == 400
assert r.data.decode() == "400 Bad Request"

from httpbin.core import app
client = app.test_client()
r = client.get('/status/599')
assert r.status_code == 599
assert r.data.decode() == "599 Unknown Error"
