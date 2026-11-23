from httpbin.core import app
import json
client = app.test_client()
resp = client.get('/get?k=v')
assert resp.status_code == 200
body = json.loads(resp.data)
# The response contains many keys; we assert the exact args mapping and that no extra keys are added to args
assert body.get('args') == {"k": "v"}
# Ensure other top‑level keys exist to catch accidental omission
assert isinstance(body.get('url'), str)
assert isinstance(body.get('headers'), dict)


from httpbin.core import app
client = app.test_client()
resp = client.post('/get', data={'ignored': 'value'})
assert resp.status_code == 405


from httpbin.core import app
import json
client = app.test_client()
resp = client.get('/get')
assert resp.status_code == 200
body = json.loads(resp.data)
assert body.get('args') == {}
# Verify that the URL reported does not contain a '?' character
assert '?' not in body.get('url', '')
