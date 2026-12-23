from httpbin.core import app
client = app.test_client()
r = client.get('/cookies')
assert r.status_code == 200
assert r.get_json() == {'cookies': {}}

from httpbin.core import app
client = app.test_client()
r = client.post('/cookies')
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
r = client.get('/cookies', headers={'Cookie': 'foo=bar'})
assert r.status_code == 200
assert r.get_json() == {'cookies': {'foo': 'bar'}}
