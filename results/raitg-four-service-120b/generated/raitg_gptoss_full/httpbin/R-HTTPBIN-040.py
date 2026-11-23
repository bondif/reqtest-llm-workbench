from httpbin.core import app
client = app.test_client()
resp = client.get('/headers', headers=[('X-Test', 'first'), ('X-Test', 'second'), ('X-Test', 'third')])
assert resp.status_code == 200
payload = resp.get_json()
assert 'X-Test' in payload['headers']
assert payload['headers']['X-Test'] == ['first', 'second', 'third']

from httpbin.core import app
client = app.test_client()
resp = client.get('/headers', headers=[('X-Test', 'first'), ('X-Test', 'second'), ('X-Test', 'third')])
assert resp.status_code == 200
payload = resp.get_json()
assert payload['headers']['X-Test'] != ['third', 'second', 'first']

from httpbin.core import app
client = app.test_client()
resp = client.get('/headers', headers=[('X-Test', 'alpha'), ('X-Test', 'beta')])
assert resp.status_code == 200
payload = resp.get_json()
assert payload['headers']['X-Test'] == ['alpha', 'beta']
