import tempfile, os
from app import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register
r = client.post('/auth/register', data={'username': 'bob', 'password': 'secret'})
assert r.status_code == 302
# login
r = client.post('/auth/login', data={'username': 'bob', 'password': 'secret'})
assert r.status_code == 302
# access create page
r = client.get('/create')
assert r.status_code == 200
assert b'<form' in r.data

import tempfile, os
from app import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
r = client.get('/create')
assert r.status_code == 302
loc = r.headers.get('Location')
assert loc.startswith('/auth/login')
assert 'next=%2Fcreate' in loc

import tempfile, os
from app import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
r = client.get('/create')
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login?next=%2Fcreate'
