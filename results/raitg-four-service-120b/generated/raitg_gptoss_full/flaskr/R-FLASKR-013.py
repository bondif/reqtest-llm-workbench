import os, tempfile
from flaskr import create_app
import flaskr.db as db_mod

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    db_mod.init_db()
client = app.test_client()

# register and login
r = client.post('/auth/register', data={'username':'u','password':'p'})
assert r.status_code == 302
r = client.post('/auth/login', data={'username':'u','password':'p'})
assert r.status_code == 302
# create a post
r = client.post('/create', data={'title':'t','body':'b'})
assert r.status_code == 302
# fetch post id
with app.app_context():
    post_id = db_mod.get_db().execute('SELECT id FROM post WHERE title=?', ('t',)).fetchone()['id']
# GET update page
r = client.get(f'/{post_id}/update')
assert r.status_code == 200
assert b'Update' in r.data

import os, tempfile
from flaskr import create_app
import flaskr.db as db_mod

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    db_mod.init_db()
client = app.test_client()

# register, login, create post
client.post('/auth/register', data={'username':'u','password':'p'})
client.post('/auth/login', data={'username':'u','password':'p'})
client.post('/create', data={'title':'t','body':'b'})
# logout to become anonymous
client.get('/auth/logout')
# fetch post id
with app.app_context():
    post_id = db_mod.get_db().execute('SELECT id FROM post WHERE title=?', ('t',)).fetchone()['id']
# attempt update as anonymous
r = client.get(f'/{post_id}/update')
assert r.status_code == 302
assert r.headers['Location'].endswith('/auth/login')

import os, tempfile
from flaskr import create_app
import flaskr.db as db_mod

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    db_mod.init_db()
client = app.test_client()

client.post('/auth/register', data={'username':'u','password':'p'})
client.post('/auth/login', data={'username':'u','password':'p'})
# request update for a non‑existent post id
r = client.get('/9999/update')
assert r.status_code == 404
assert b"doesn't exist" in r.data
