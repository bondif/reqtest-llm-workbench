from httpbin.core import app
client = app.test_client()
# set cookies foo=bar and baz=qux via query string
r = client.get('/cookies/set?foo=bar&baz=qux')
assert r.status_code == 302
assert r.headers['Location'].endswith('/cookies')
# follow redirect to view cookies
r2 = client.get('/cookies')
assert r2.get_json() == {"cookies": {"foo": "bar", "baz": "qux"}}

from httpbin.core import app
client = app.test_client()
r = client.post('/cookies/set?foo=bar')
assert r.status_code == 405
# ensure no cookie was set
r2 = client.get('/cookies')
assert r2.get_json() == {"cookies": {}}

from httpbin.core import app
client = app.test_client()
r = client.get('/cookies/set')
assert r.status_code == 302
assert r.headers['Location'].endswith('/cookies')
r2 = client.get('/cookies')
assert r2.get_json() == {"cookies": {}}
