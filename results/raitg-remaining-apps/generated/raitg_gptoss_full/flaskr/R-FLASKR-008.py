import tempfile, os
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)

app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# Register user
r = client.post('/auth/register', data={'username': 'user_pos', 'password': 'pass'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

# Login
r = client.post('/auth/login', data={'username': 'user_pos', 'password': 'pass'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

# Check session cookie
cookies = [c for c in client.cookie_jar if c.name == 'session']
assert len(cookies) == 1
cookie = cookies[0]
assert cookie.value != ''
assert cookie.value is not None

os.unlink(db_path)

import tempfile, os
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)

app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# Register user
r = client.post('/auth/register', data={'username': 'user_neg', 'password': 'pass'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

# Attempt login with wrong password
r = client.post('/auth/login', data={'username': 'user_neg', 'password': 'wrong'})
assert r.status_code == 200
assert b'Incorrect password.' in r.data

os.unlink(db_path)

import tempfile, os
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)

app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# Register user
r = client.post('/auth/register', data={'username': 'user_bnd', 'password': 'pass'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

# Login
r = client.post('/auth/login', data={'username': 'user_bnd', 'password': 'pass'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

# Access protected route
r = client.get('/blog/create')
assert r.status_code == 200

os.unlink(db_path)
