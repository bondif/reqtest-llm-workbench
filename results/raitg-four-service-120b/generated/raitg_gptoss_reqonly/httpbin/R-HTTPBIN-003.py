from httpbin.core import app
client = app.test_client()
resp = client.get('/get')
assert resp.status_code == 200
payload = resp.get_json()
assert isinstance(payload, dict)
assert payload.get('url', '').endswith('/get')


from httpbin.core import app
client = app.test_client()
resp = client.post('/get')
assert resp.status_code == 405
assert b'Method Not Allowed' in resp.data


from httpbin.core import app
client = app.test_client()
resp = client.head('/get')
assert resp.status_code == 405
