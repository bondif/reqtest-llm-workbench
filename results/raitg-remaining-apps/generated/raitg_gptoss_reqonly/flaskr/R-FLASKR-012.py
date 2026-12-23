from app import app
client = app.test_client()
resp = client.get('/create', follow_redirects=False)
assert resp.status_code == 302
assert resp.headers['Location'].endswith('/auth/login')

from app import app
client = app.test_client()
# Log in
resp = client.post('/auth/login', data={'username':'user','password':'pass'}, follow_redirects=True)
assert resp.status_code == 200
# Access create
resp = client.get('/create')
assert resp.status_code == 200

from app import app
client = app.test_client()
# Log in
client.post('/auth/login', data={'username':'user','password':'pass'}, follow_redirects=True)
# Simulate session expiration by clearing cookies
client.cookie_jar.clear()
# Attempt to access create
resp = client.get('/create', follow_redirects=False)
assert resp.status_code == 302
assert resp.headers['Location'].endswith('/auth/login')
