from httpbin.core import app
client = app.test_client()
resp = client.get('/status/200')
assert resp.status_code == 200

from httpbin.core import app
client = app.test_client()
resp = client.get('/status/700')
assert resp.status_code == 404

from httpbin.core import app
client = app.test_client()
low = client.get('/status/100')
high = client.get('/status/599')
assert low.status_code == 100
assert high.status_code == 599
