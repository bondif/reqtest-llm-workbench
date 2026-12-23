from httpbin.core import app
client = app.test_client()
r = client.get('/redirect-to?url=http://example.com')
assert r.status_code == 302
assert r.headers['Location'] == 'http://example.com'

from httpbin.core import app
client = app.test_client()
try:
    client.get('/redirect-to')
except KeyError:
    pass
else:
    assert False, "Expected KeyError when 'url' param missing"

from httpbin.core import app
client = app.test_client()
# status_code 300
r = client.get('/redirect-to?url=http://example.com&status_code=300')
assert r.status_code == 300
# status_code 399
r = client.get('/redirect-to?url=http://example.com&status_code=399')
assert r.status_code == 399
# status_code 299 (should remain 302)
r = client.get('/redirect-to?url=http://example.com&status_code=299')
assert r.status_code == 302
# status_code 400 (should remain 302)
r = client.get('/redirect-to?url=http://example.com&status_code=400')
assert r.status_code == 302
