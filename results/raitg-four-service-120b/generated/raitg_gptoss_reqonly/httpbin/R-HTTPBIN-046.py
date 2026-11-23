from httpbin.core import app
client = app.test_client()
response = client.post('/status/200')
assert response.status_code == 200
assert response.data == b''

from httpbin.core import app
client = app.test_client()
response = client.post('/status/abc')
assert response.status_code == 404

from httpbin.core import app
client = app.test_client()
response = client.post('/status/100')
assert response.status_code == 100
assert response.data == b''
