from httpbin.core import app
client = app.test_client()
r = client.get('/cookies/set?foo=bar', follow_redirects=True)
assert r.status_code == 200
data = r.get_json()
assert data['cookies']['foo'] == 'bar'
cookie = next((c for c in client.cookie_jar if c.name == 'foo'), None)
assert cookie is not None
assert cookie.value == 'bar'

from httpbin.core import app
client = app.test_client()
r = client.get('/cookies/set?=bar', follow_redirects=True)
assert r.status_code == 200
data = r.get_json()
assert '' not in data['cookies']
cookie = next((c for c in client.cookie_jar if c.name == ''), None)
assert cookie is None

from httpbin.core import app
client = app.test_client()
r = client.get('/cookies/set?foo=', follow_redirects=True)
assert r.status_code == 200
data = r.get_json()
assert data['cookies']['foo'] == ''
cookie = next((c for c in client.cookie_jar if c.name == 'foo'), None)
assert cookie is not None
assert cookie.value == ''
