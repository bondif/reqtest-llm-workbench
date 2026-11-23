import os, tempfile
from flaskr import create_app
from flaskr.db import get_db

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# register and login as author
client.post('/auth/register', data={'username': 'author', 'password': 'pass'})
client.post('/auth/login', data={'username': 'author', 'password': 'pass'})

# create a post
client.post('/create', data={'title': 't', 'body': 'b'})

# fetch post id
with app.app_context():
    post = get_db().execute('SELECT id FROM post WHERE title = ?', ('t',)).fetchone()
post_id = post['id']

# update the post
resp = client.post(f'/{post_id}/update', data={'title': 'new', 'body': 'newb'})
assert resp.status_code == 302
assert resp.headers['Location'] == '/'

import os, tempfile
from flaskr import create_app
from flaskr.db import get_db

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# register author and other user
client.post('/auth/register', data={'username': 'author', 'password': 'pass'})
client.post('/auth/register', data={'username': 'other', 'password': 'pass'})

# login as author and create a post
client.post('/auth/login', data={'username': 'author', 'password': 'pass'})
client.post('/create', data={'title': 't', 'body': 'b'})
client.get('/auth/logout')

# login as other user
client.post('/auth/login', data={'username': 'other', 'password': 'pass'})

# fetch post id created by author
with app.app_context():
    post = get_db().execute('SELECT id FROM post WHERE title = ?', ('t',)).fetchone()
post_id = post['id']

# attempt to update the post as non‑author
resp = client.post(f'/{post_id}/update', data={'title': 'hacked', 'body': 'hacked'})
assert resp.status_code == 403

import os, tempfile
from flaskr import create_app
from flaskr.db import get_db

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# register and login as author, create a post
client.post('/auth/register', data={'username': 'author', 'password': 'pass'})
client.post('/auth/login', data={'username': 'author', 'password': 'pass'})
client.post('/create', data={'title': 't', 'body': 'b'})
client.get('/auth/logout')

# fetch post id
with app.app_context():
    post = get_db().execute('SELECT id FROM post WHERE title = ?', ('t',)).fetchone()
post_id = post['id']

# attempt update without being logged in
resp = client.post(f'/{post_id}/update', data={'title': 'new', 'body': 'newb'})
assert resp.status_code == 302
assert '/auth/login' in resp.headers['Location']
