import os, tempfile
from flaskr import create_app
from flaskr.db import init_db, get_db

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    init_db()
client = app.test_client()
# register and login author
client.post('/auth/register', data={'username': 'author', 'password': 'secret'})
client.post('/auth/login', data={'username': 'author', 'password': 'secret'})
# create a post
client.post('/create', data={'title': 'My Title', 'body': 'My Body'})
# fetch post id
with app.app_context():
    post = get_db().execute('SELECT id FROM post WHERE title = ?', ('My Title',)).fetchone()
post_id = post['id']
# request update page
resp = client.get(f'/{post_id}/update')
assert resp.status_code == 200
assert b'value="My Title"' in resp.data
assert b'>My Body<' in resp.data

import os, tempfile
from flaskr import create_app
from flaskr.db import init_db, get_db

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    init_db()
client = app.test_client()
# author registers, logs in and creates a post
client.post('/auth/register', data={'username': 'author', 'password': 'secret'})
client.post('/auth/login', data={'username': 'author', 'password': 'secret'})
client.post('/create', data={'title': 'Secret Title', 'body': 'Secret Body'})
with app.app_context():
    post = get_db().execute('SELECT id FROM post WHERE title = ?', ('Secret Title',)).fetchone()
post_id = post['id']
# author logs out
client.get('/auth/logout')
# intruder registers and logs in
client.post('/auth/register', data={'username': 'intruder', 'password': 'bad'})
client.post('/auth/login', data={'username': 'intruder', 'password': 'bad'})
# intruder attempts to access update page
resp = client.get(f'/{post_id}/update')
assert resp.status_code == 403

import os, tempfile
from flaskr import create_app
from flaskr.db import init_db

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    init_db()
client = app.test_client()
# register and login author (no post needed)
client.post('/auth/register', data={'username': 'author', 'password': 'secret'})
client.post('/auth/login', data={'username': 'author', 'password': 'secret'})
# request update for a non‑existent post id (boundary value 0)
resp = client.get('/0/update')
assert resp.status_code == 404
