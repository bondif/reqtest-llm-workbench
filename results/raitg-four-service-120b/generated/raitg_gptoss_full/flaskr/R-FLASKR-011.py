from flaskr import create_app
import tempfile, os
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register user
r = client.post('/auth/register', data={'username': 'u', 'password': 'p'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
# login
r = client.post('/auth/login', data={'username': 'u', 'password': 'p'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
# logout
r = client.get('/auth/logout')
assert r.status_code == 302
assert r.headers['Location'] == '/'
# protected page should redirect to login (session cleared)
r = client.get('/create')
assert r.status_code == 302
assert r.headers['Location'].endswith('/auth/login')

from flaskr import create_app
import tempfile, os
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# logout without login
r = client.get('/auth/logout')
assert r.status_code == 302
assert r.headers['Location'] == '/'
# protected page should still redirect to login
r = client.get('/create')
assert r.status_code == 302
assert r.headers['Location'].endswith('/auth/login')

from flaskr import create_app
import tempfile, os
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register user
client.post('/auth/register', data={'username': 'b', 'password': 'b'})
# first login
r = client.post('/auth/login', data={'username': 'b', 'password': 'b'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
# logout
r = client.get('/auth/logout')
assert r.status_code == 302
assert r.headers['Location'] == '/'
# second login
r = client.post('/auth/login', data={'username': 'b', 'password': 'b'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
# protected page should be accessible
r = client.get('/create')
assert r.status_code == 200
