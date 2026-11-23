from httpbin.core import app
client = app.test_client()
r = client.delete('/delete?test=val', data={'field': 'value'})
assert r.status_code == 200
j = r.get_json()
assert j['args'] == {'test': 'val'}
assert j['form'] == {'field': 'value'}
assert j['json'] is None
assert 'field=value' in j['data']
assert j['url'].endswith('/delete?test=val')
assert j['headers']['Host'] == 'localhost'

from httpbin.core import app
client = app.test_client()
r = client.get('/delete')
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
r = client.delete('/delete')
assert r.status_code == 200
j = r.get_json()
assert j['args'] == {}
assert j['form'] == {}
assert j['json'] is None
assert j['data'] == ''
assert j['url'].endswith('/delete')
assert j['headers']['Host'] == 'localhost'
