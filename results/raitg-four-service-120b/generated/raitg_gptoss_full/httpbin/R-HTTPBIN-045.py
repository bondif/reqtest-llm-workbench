from httpbin.core import app
client = app.test_client()
r = client.get('/status/404')
assert r.status_code == 404
assert r.data.decode('utf-8') == 'Not Found'

from httpbin.core import app
client = app.test_client()
r = client.get('/status/400')
assert r.status_code == 400
assert r.data.decode('utf-8') == 'Bad Request'

from httpbin.core import app
client = app.test_client()
r = client.get('/status/599')
assert r.status_code == 599
assert r.data.decode('utf-8') == 'Network Connect Timeout Error'

from httpbin.core import app
client = app.test_client()
r = client.get('/status/abc')
assert r.status_code == 400
assert r.data.decode('utf-8') == 'Invalid status code'
