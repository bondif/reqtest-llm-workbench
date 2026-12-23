from httpbin.core import app
client = app.test_client()
response = client.delete('/delete?foo=bar', json={"key":"value"})
assert response.status_code == 200
resp = response.get_json()
assert resp['url'].endswith('/delete')
assert resp['args'] == {'foo': 'bar'}
assert resp['form'] == {}
assert resp['data'] == '{"key":"value"}'
assert resp['json'] == {'key':'value'}
assert resp['origin'] == '127.0.0.1'
assert resp['method'] == 'DELETE'

from httpbin.core import app
client = app.test_client()
response = client.delete('/delete', data='not json')
assert response.status_code == 200
resp = response.get_json()
assert resp['json'] is None

from httpbin.core import app
client = app.test_client()
response = client.delete('/delete')
assert response.status_code == 200
resp = response.get_json()
assert resp['args'] == {}
assert resp['form'] == {}
assert resp['data'] == ''
assert resp['json'] is None
assert resp['origin'] == '127.0.0.1'
assert resp['url'].endswith('/delete')
