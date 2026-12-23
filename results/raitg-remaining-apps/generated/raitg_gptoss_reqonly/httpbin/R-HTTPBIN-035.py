from httpbin.core import app
client = app.test_client()
r = client.get('/get')
assert r.status_code == 200
assert r.headers['Content-Type'] == 'application/json'
data = r.get_json()
assert isinstance(data, dict)
assert 'url' in data

from httpbin.core import app
client = app.test_client()
r = client.post('/get')
assert r.status_code == 405
assert r.headers['Content-Type'] == 'application/json'
data = r.get_json()
assert isinstance(data, dict)
assert 'message' in data

from httpbin.core import app
client = app.test_client()
endpoints = {
    '/get': 'get',
    '/post': 'post',
    '/put': 'put',
    '/patch': 'patch',
    '/delete': 'delete'
}
for ep, method in endpoints.items():
    r = getattr(client, method)(ep)
    assert r.status_code == 200
    assert r.headers['Content-Type'] == 'application/json'
    data = r.get_json()
    assert isinstance(data, dict)
