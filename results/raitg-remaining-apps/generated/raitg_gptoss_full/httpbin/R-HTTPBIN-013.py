from httpbin.core import app
client = app.test_client()
env_headers = {
    'X-Varnish': '123',
    'X-Request-Start': '456',
    'X-Real-Ip': '5.6.7.8',
    'X-Forwarded-Proto': 'https',
    'X-Forwarded-For': '1.2.3.4',
    'X-Request-Id': 'abc',
    'Via': '1.1',
}
other_headers = {'User-Agent': 'pytest'}
headers = {**env_headers, **other_headers}
r = client.get('/headers?show_env=1', headers=headers)
assert r.status_code == 200
data = r.get_json()
assert 'headers' in data
for key in env_headers:
    assert key in data['headers']
for key in other_headers:
    assert key in data['headers']

from httpbin.core import app
client = app.test_client()
env_headers = {
    'X-Varnish': '123',
    'X-Request-Start': '456',
    'X-Real-Ip': '5.6.7.8',
    'X-Forwarded-Proto': 'https',
    'X-Forwarded-For': '1.2.3.4',
    'X-Request-Id': 'abc',
    'Via': '1.1',
}
other_headers = {'User-Agent': 'pytest'}
headers = {**env_headers, **other_headers}
r = client.get('/headers', headers=headers)
assert r.status_code == 200
data = r.get_json()
assert 'headers' in data
for key in env_headers:
    assert key not in data['headers']
for key in other_headers:
    assert key in data['headers']

from httpbin.core import app
client = app.test_client()
env_headers = {
    'X-Varnish': '123',
    'X-Request-Start': '456',
    'X-Real-Ip': '5.6.7.8',
    'X-Forwarded-Proto': 'https',
    'X-Forwarded-For': '1.2.3.4',
    'X-Request-Id': 'abc',
    'Via': '1.1',
}
other_headers = {'User-Agent': 'pytest'}
headers = {**env_headers, **other_headers}
r = client.get('/headers?show_env=0', headers=headers)
assert r.status_code == 200
data = r.get_json()
assert 'headers' in data
for key in env_headers:
    assert key not in data['headers']
for key in other_headers:
    assert key in data['headers']
