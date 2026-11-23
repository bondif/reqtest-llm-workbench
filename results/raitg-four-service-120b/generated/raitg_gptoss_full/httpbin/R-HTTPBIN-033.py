from httpbin.core import app
client = app.test_client()
client.set_cookie('localhost', 'session', 'abc', domain='localhost')
resp = client.get('/cookies')
assert resp.status_code == 200
payload = resp.get_json()
assert isinstance(payload, dict)
assert 'cookies' in payload
assert 'session' in payload['cookies']
assert payload['cookies']['session'] == 'abc'

from httpbin.core import app
client = app.test_client()
client.set_cookie('localhost', 'badcookie', 'xyz', domain='example.com')
resp = client.get('/cookies')
assert resp.status_code == 200
payload = resp.get_json()
assert isinstance(payload, dict)
assert 'cookies' in payload
assert 'badcookie' not in payload['cookies']

from httpbin.core import app
client = app.test_client()
client.set_cookie('localhost', 'hostonly', '123', domain='')
resp = client.get('/cookies')
assert resp.status_code == 200
payload = resp.get_json()
assert isinstance(payload, dict)
assert 'cookies' in payload
assert 'hostonly' in payload['cookies']
assert payload['cookies']['hostonly'] == '123'
