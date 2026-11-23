import tempfile, os
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.post('/auth/register', data={'username': 'u', 'password': 'p'})
assert resp.status_code == 302
assert resp.headers.get('Location') == '/auth/login'

import tempfile, os
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.post('/auth/register', data={'password': 'p'})
assert resp.status_code == 200
assert b'Username is required.' in resp.data

import tempfile, os
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.post('/auth/register', data={'username': '', 'password': 'p'})
assert resp.status_code == 200
assert b'Username is required.' in resp.data
