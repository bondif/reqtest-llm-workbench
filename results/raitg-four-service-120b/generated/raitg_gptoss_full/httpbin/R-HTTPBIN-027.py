from httpbin.core import app
client = app.test_client()
response = client.get('/redirect-to?url=http://example.com')
assert response.status_code == 302
assert response.headers['Location'] == 'http://example.com'

from httpbin.core import app
client = app.test_client()
response = client.get('/redirect-to')
assert response.status_code == 400

from httpbin.core import app
client = app.test_client()
url = 'http://example.com'
# lower bound
resp_low = client.get(f'/redirect-to?url={url}&status_code=300')
assert resp_low.status_code == 300
assert resp_low.headers['Location'] == url
# upper bound
resp_high = client.get(f'/redirect-to?url={url}&status_code=399')
assert resp_high.status_code == 399
assert resp_high.headers['Location'] == url
# just below lower bound (should fall back to default 302)
resp_invalid = client.get(f'/redirect-to?url={url}&status_code=299')
assert resp_invalid.status_code == 302
assert resp_invalid.headers['Location'] == url
