import os, tempfile
from flaskr import create_app
from flaskr.db import get_db

fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register and login
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})
# create a post
client.post('/create', data={'title': 'orig', 'body': 'b'})
with app.app_context():
    row = get_db().execute('SELECT id FROM post WHERE title = ?', ('orig',)).fetchone()
    pid = row['id']
# update with valid title
resp = client.post(f'/{pid}/update', data={'title': 'new', 'body': 'b2'})
assert resp.status_code == 302
assert resp.headers['Location'] == '/'
# follow redirect to index and verify new title
index = client.get('/')
assert b'new' in index.data

import os, tempfile
from flaskr import create_app
from flaskr.db import get_db

fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})
client.post('/create', data={'title': 'orig', 'body': 'b'})
with app.app_context():
    pid = get_db().execute('SELECT id FROM post WHERE title = ?', ('orig',)).fetchone()['id']
resp = client.post(f'/{pid}/update', data={'title': '', 'body': 'b2'})
assert resp.status_code == 200
assert b'Title is required.' in resp.data

import os, tempfile
from flaskr import create_app
from flaskr.db import get_db

fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})
client.post('/create', data={'title': 'orig', 'body': 'b'})
with app.app_context():
    pid = get_db().execute('SELECT id FROM post WHERE title = ?', ('orig',)).fetchone()['id']
resp = client.post(f'/{pid}/update', data={'title': ' ', 'body': 'b2'})
assert resp.status_code == 302
assert resp.headers['Location'] == '/'
