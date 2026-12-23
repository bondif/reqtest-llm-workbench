from httpbin.core import app
client = app.test_client()
headers = [('X-Test', 'first'), ('X-Test', 'second'), ('X-Test', 'third')]
r = client.get('/headers', headers=headers)
assert r.status_code == 200
data = r.get_json()
assert data['headers']['X-Test'] == 'first, second, third'

from httpbin.core import app
client = app.test_client()
headers = [('X-Test', 'first'), ('X-Test', 'second')]
r = client.post('/headers', headers=headers)
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
headers = [('X-Test', 'first'), ('X-Test', 'second')]
r = client.get('/headers', headers=headers)
assert r.status_code == 200
data = r.get_json()
assert data['headers']['X-Test'] == 'first, second'
