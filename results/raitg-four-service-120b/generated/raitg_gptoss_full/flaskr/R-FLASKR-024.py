import tempfile, os
from app import create_app

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register and login first user
client.post('/auth/register', data={'username': 'alice', 'password': 'a'})
client.post('/auth/login', data={'username': 'alice', 'password': 'a'})
# create a post as alice
client.post('/create', data={'title': 't', 'body': 'b'})
# fetch index and verify alice appears
r = client.get('/')
assert r.status_code == 200
assert b'alice' in r.data
# logout alice, register and login second user
client.get('/auth/logout')
client.post('/auth/register', data={'username': 'bob', 'password': 'b'})
client.post('/auth/login', data={'username': 'bob', 'password': 'b'})
# create a post as bob
client.post('/create', data={'title': 't2', 'body': 'b2'})
r2 = client.get('/')
assert r2.status_code == 200
assert b'bob' in r2.data

import tempfile, os
from app import create_app

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# attempt to create a post without logging in
r = client.post('/create', data={'title': 't', 'body': 'b'})
assert r.status_code == 302
assert '/auth/login' in r.headers.get('Location', '')
# index should not contain the title of the failed post
r2 = client.get('/')
assert r2.status_code == 200
assert b't' not in r2.data

import tempfile, os
from app import create_app

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register user with minimal username length
client.post('/auth/register', data={'username': 'x', 'password': 'a'})
client.post('/auth/login', data={'username': 'x', 'password': 'a'})
client.post('/create', data={'title': 't', 'body': 'b'})
r = client.get('/')
assert r.status_code == 200
assert b'x' in r.data
# ensure the single character is not part of a longer accidental string
assert b'xx' not in r.data
