from httpbin.core import app
client = app.test_client()
url = 'http://example.com/target'
resp = client.post('/redirect-to', data={'url': url, 'status_code': '307'})
assert resp.status_code == 307
loc = resp.headers.get('Location')
assert loc == url or loc == url.encode('utf-8')

from httpbin.core import app
client = app.test_client()
resp = client.post('/redirect-to', data={})
assert resp.status_code == 500

from httpbin.core import app
client = app.test_client()
url = 'http://example.org/boundary'
resp = client.get(f'/redirect-to?url={url}&status_code=300')
assert resp.status_code == 300
loc = resp.headers.get('Location')
assert loc == url or loc == url.encode('utf-8')
