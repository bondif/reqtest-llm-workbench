from httpbin.core import app
client = app.test_client()
# Send POST with two form fields
r = client.post('/post', data={'foo': 'bar', 'baz': 'qux'})
assert r.status_code == 200
resp = r.get_json()
# URL should end with /post
assert resp['url'].endswith('/post')
# No query args
assert resp['args'] == {}
# Form data echoed back
assert resp['form'] == {'foo': 'bar', 'baz': 'qux'}
# Raw data should be URL‑encoded string
assert resp['data'] == 'foo=bar&baz=qux'
# Origin should be the test client IP
assert resp['origin'] == '127.0.0.1'
# No JSON payload
assert resp['json'] is None
# Headers should include Content‑Type
assert 'Content-Type' in resp['headers']
assert resp['headers']['Content-Type'].startswith('application/x-www-form-urlencoded')

from httpbin.core import app
client = app.test_client()
# GET to POST endpoint should be forbidden
r = client.get('/post')
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
# Send POST with duplicate form key
r = client.post('/post', data=[('dup', 'one'), ('dup', 'two')])
assert r.status_code == 200
resp = r.get_json()
# Form should contain list of values
assert resp['form'] == {'dup': ['one', 'two']}
# Raw data should reflect both values
assert resp['data'] == 'dup=one&dup=two'
# No JSON payload
assert resp['json'] is None
