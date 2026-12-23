from flaskr import create_app
import tempfile, os

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# Register unique user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'password'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

from flaskr import create_app
import tempfile, os

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# Register first user
r1 = client.post('/auth/register', data={'username': 'bob', 'password': 'password'})
assert r1.status_code == 302
assert r1.headers['Location'] == '/auth/login'

# Attempt duplicate
r2 = client.post('/auth/register', data={'username': 'bob', 'password': 'password'})
assert r2.status_code == 200
assert b'User bob is already registered.' in r2.data

from flaskr import create_app
import tempfile, os

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

long_user = 'a' * 255
# Register first
r1 = client.post('/auth/register', data={'username': long_user, 'password': 'password'})
assert r1.status_code == 302
assert r1.headers['Location'] == '/auth/login'

# Duplicate
r2 = client.post('/auth/register', data={'username': long_user, 'password': 'password'})
assert r2.status_code == 200
expected_msg = f'User {long_user} is already registered.'.encode()
assert expected_msg in r2.data
