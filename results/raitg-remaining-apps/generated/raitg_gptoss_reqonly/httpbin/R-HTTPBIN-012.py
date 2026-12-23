from httpbin.core import app
client = app.test_client()
headers = {'X-Test-Header': 'TestValue', 'User-Agent': 'pytest'}
r = client.get('/headers', headers=headers)
assert r.status_code == 200
data = r.get_json()
assert data['headers']['X-Test-Header'] == 'TestValue'
assert data['headers']['User-Agent'] == 'pytest'

from httpbin.core import app
client = app.test_client()
r = client.post('/headers')
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
# 99 headers
headers_99 = {f'X-Header-{i}': f'Value-{i}' for i in range(99)}
r99 = client.get('/headers', headers=headers_99)
assert r99.status_code == 200
data99 = r99.get_json()
for i in range(99):
    assert data99['headers'][f'X-Header-{i}'] == f'Value-{i}'
# 100 headers
headers_100 = {f'X-Header-{i}': f'Value-{i}' for i in range(100)}
r100 = client.get('/headers', headers=headers_100)
assert r100.status_code == 200
data100 = r100.get_json()
for i in range(100):
    assert data100['headers'][f'X-Header-{i}'] == f'Value-{i}'
# 101 headers
headers_101 = {f'X-Header-{i}': f'Value-{i}' for i in range(101)}
r101 = client.get('/headers', headers=headers_101)
assert r101.status_code == 200
data101 = r101.get_json()
for i in range(101):
    assert data101['headers'][f'X-Header-{i}'] == f'Value-{i}'
