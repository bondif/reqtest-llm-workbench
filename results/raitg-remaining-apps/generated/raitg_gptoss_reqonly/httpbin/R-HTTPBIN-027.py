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
response = client.get('/redirect-to?url=')
assert response.status_code == 400
