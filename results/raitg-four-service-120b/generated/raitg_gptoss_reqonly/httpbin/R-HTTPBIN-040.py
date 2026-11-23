from httpbin.core import app
client = app.test_client()
resp = client.get('/headers', headers=[('X-Test', 'a'), ('X-Test', 'b'), ('X-Test', 'c')])
assert resp.status_code == 200
payload = resp.get_json()
assert isinstance(payload, dict)
assert 'headers' in payload
raw = payload['headers'].get('X-Test')
assert raw is not None
parts = [p.strip() for p in raw.split(',')]
assert parts == ['a', 'b', 'c']

from httpbin.core import app
client = app.test_client()
resp = client.get('/headers', headers=[('Invalid Header', 'value')])
assert resp.status_code == 400

from httpbin.core import app
client = app.test_client()
resp = client.get('/headers', headers=[('X-Test', 'first'), ('X-Test', 'second')])
assert resp.status_code == 200
payload = resp.get_json()
assert isinstance(payload, dict)
raw = payload['headers'].get('X-Test')
assert raw is not None
parts = [p.strip() for p in raw.split(',')]
assert parts == ['first', 'second']
