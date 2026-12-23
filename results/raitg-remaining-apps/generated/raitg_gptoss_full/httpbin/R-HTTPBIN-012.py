from httpbin.core import app
client = app.test_client()
# Positive test: custom header is echoed
r = client.get('/headers', headers={'X-Custom-Header': 'TestValue'})
assert r.status_code == 200
data = r.get_json()
assert data['headers']['X-Custom-Header'] == 'TestValue'


from httpbin.core import app
client = app.test_client()
# Negative test: environment header is filtered out
r = client.get('/headers', headers={'X-Forwarded-For': '1.2.3.4'})
assert r.status_code == 200
data = r.get_json()
assert 'X-Forwarded-For' not in data['headers']


from httpbin.core import app
client = app.test_client()
# Boundary test: empty header value is preserved
r = client.get('/headers', headers={'X-Empty-Header': ''})
assert r.status_code == 200
data = r.get_json()
assert data['headers']['X-Empty-Header'] == ''
