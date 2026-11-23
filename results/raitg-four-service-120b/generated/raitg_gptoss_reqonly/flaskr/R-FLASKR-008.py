import tempfile, os
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# register a known user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'wonderland'})
assert r.status_code == 302

# perform login with correct credentials
r = client.post('/auth/login', data={'username': 'alice', 'password': 'wonderland'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

# verify session cookie exists
cookie_names = [c.name for c in client.cookie_jar]
assert 'session' in cookie_names

# verify Flask session contains user_id
with client.session_transaction() as sess:
    assert 'user_id' in sess
    assert isinstance(sess['user_id'], int)

import tempfile, os
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# register the user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'wonderland'})
assert r.status_code == 302

# attempt login with wrong password
r = client.post('/auth/login', data={'username': 'alice', 'password': 'wrongpwd'})
assert r.status_code == 200
assert b'Invalid username or password' in r.data

import tempfile, os
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# attempt login with empty username
r = client.post('/auth/login', data={'username': '', 'password': 'any'})
assert r.status_code == 200
assert b'Username is required' in r.data
