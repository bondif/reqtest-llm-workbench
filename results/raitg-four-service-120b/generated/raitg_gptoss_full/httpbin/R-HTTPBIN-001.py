from httpbin.core import app
client = app.test_client()
# Positive case with query parameters and custom header
r = client.get('/get?foo=bar&empty=', headers={'X-Custom': 'test'})
assert r.status_code == 200
j = r.get_json()
assert isinstance(j, dict)
assert j['url'].endswith('/get?foo=bar&empty=')
assert j['args'] == {'foo': 'bar', 'empty': ''}
assert j['headers']['X-Custom'] == 'test'
assert j['origin'] == '127.0.0.1'

from httpbin.core import app
client = app.test_client()
# Negative case: unsupported method
r = client.post('/get')
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
# Boundary case: zero query parameters
r = client.get('/get')
assert r.status_code == 200
j = r.get_json()
assert isinstance(j, dict)
assert j['args'] == {}
assert j['url'].endswith('/get')
assert j['origin'] == '127.0.0.1'
