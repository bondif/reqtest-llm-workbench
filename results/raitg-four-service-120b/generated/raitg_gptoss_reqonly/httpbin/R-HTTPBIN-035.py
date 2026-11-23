from httpbin.core import app
client = app.test_client()
resp = client.get('/get')
assert resp.status_code == 200
assert resp.headers.get('Content-Type') == 'application/json'
payload = resp.get_json()
assert isinstance(payload, dict)
assert payload.get('url').endswith('/get')

from httpbin.core import app
client = app.test_client()
resp = client.get('/nonexistent')
assert resp.status_code == 404
assert resp.headers.get('Content-Type') != 'application/json'

from httpbin.core import app
import json
client = app.test_client()
resp = client.post('/post', data=json.dumps({}), content_type='application/json')
assert resp.status_code == 200
assert resp.headers.get('Content-Type') == 'application/json'
payload = resp.get_json()
assert payload.get('json') == {}
