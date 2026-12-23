import os, tempfile
from flaskr import create_app

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

client.post('/auth/register', data={'username': 'author', 'password': 'pass'})
client.post('/auth/login', data={'username': 'author', 'password': 'pass'})
r = client.post('/post/create', data={'title': 'Test Post', 'body': 'Body'})
assert r.status_code == 302
post_id = r.headers['Location'].split('/')[-1]

r = client.post(f'/{post_id}/delete')
assert r.status_code == 302
assert r.headers['Location'] == '/'

r = client.get('/')
assert b'Test Post' not in r.data

import os, tempfile
from flaskr import create_app

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

client.post('/auth/register', data={'username': 'author', 'password': 'pass'})
client.post('/auth/register', data={'username': 'other', 'password': 'pass'})
client.post('/auth/login', data={'username': 'author', 'password': 'pass'})
r = client.post('/post/create', data={'title': 'Secret', 'body': 'Body'})
assert r.status_code == 302
post_id = r.headers['Location'].split('/')[-1]

client.post('/auth/login', data={'username': 'other', 'password': 'pass'})

r = client.post(f'/{post_id}/delete')
assert r.status_code == 403

r = client.get('/')
assert b'Secret' in r.data

import os, tempfile
from flaskr import create_app

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

client.post('/auth/register', data={'username': 'user', 'password': 'pass'})
client.post('/auth/login', data={'username': 'user', 'password': 'pass'})

r = client.post('/0/delete')
assert r.status_code == 404
