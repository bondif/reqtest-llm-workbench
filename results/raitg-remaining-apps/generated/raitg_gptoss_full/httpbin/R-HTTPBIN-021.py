from httpbin.core import app
client = app.test_client()

# first redirect
r1 = client.get('/redirect/2', follow_redirects=False)
assert r1.status_code == 302
assert r1.headers['Location'] == '/redirect/1'

# second redirect
r2 = client.get(r1.headers['Location'], follow_redirects=False)
assert r2.status_code == 302
assert r2.headers['Location'] == '/get'

# final get
r3 = client.get(r2.headers['Location'], follow_redirects=False)
assert r3.status_code == 200
data = r3.get_json()
assert data['url'].endswith('/get')

from httpbin.core import app
client = app.test_client()

r1 = client.get('/redirect/1', follow_redirects=False)
assert r1.status_code == 302
assert r1.headers['Location'] == '/get'

r2 = client.get(r1.headers['Location'], follow_redirects=False)
assert r2.status_code == 200
data = r2.get_json()
assert data['url'].endswith('/get')

from httpbin.core import app
client = app.test_client()

r = client.get('/redirect/0', follow_redirects=False)
assert r.status_code == 500
