import os, tempfile
from flaskr import create_app
from flaskr.db import get_db

tmp_fd, tmp_path = tempfile.mkstemp(); os.close(tmp_fd)
app = create_app({'TESTING': True, 'DATABASE': tmp_path})
client = app.test_client()
# register user
r = client.post('/auth/register', data={'username': 'u', 'password': 'p'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
# login user
r = client.post('/auth/login', data={'username': 'u', 'password': 'p'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
# create a post
r = client.post('/create', data={'title': 'Orig', 'body': 'Orig body'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
# fetch post id from DB
with app.app_context():
    db = get_db()
    row = db.execute('SELECT id FROM post WHERE title = ?', ('Orig',)).fetchone()
    post_id = row['id']
# update the post with new title/body
r = client.post(f'/{post_id}/update', data={'title': 'New Title', 'body': 'New Body'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
# verify title changed on index page
r = client.get('/')
assert b'New Title' in r.data

import os, tempfile
from flaskr import create_app
from flaskr.db import get_db

tmp_fd, tmp_path = tempfile.mkstemp(); os.close(tmp_fd)
app = create_app({'TESTING': True, 'DATABASE': tmp_path})
client = app.test_client()
# register and login
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})
# create a post
client.post('/create', data={'title': 'Orig', 'body': 'Orig body'})
with app.app_context():
    db = get_db()
    post_id = db.execute('SELECT id FROM post WHERE title = ?', ('Orig',)).fetchone()['id']
# attempt update with missing title
r = client.post(f'/{post_id}/update', data={'title': '', 'body': 'Anything'})
assert r.status_code == 200
assert b'Title is required.' in r.data

import os, tempfile
from flaskr import create_app
from flaskr.db import get_db

tmp_fd, tmp_path = tempfile.mkstemp(); os.close(tmp_fd)
app = create_app({'TESTING': True, 'DATABASE': tmp_path})
client = app.test_client()
# register and login
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})
# create a post
client.post('/create', data={'title': 'Orig', 'body': 'Orig body'})
with app.app_context():
    db = get_db()
    post_id = db.execute('SELECT id FROM post WHERE title = ?', ('Orig',)).fetchone()['id']
# update with empty body
r = client.post(f'/{post_id}/update', data={'title': 'Only Title', 'body': ''})
assert r.status_code == 302
assert r.headers['Location'] == '/'
# verify DB reflects empty body and new title
with app.app_context():
    db = get_db()
    row = db.execute('SELECT title, body FROM post WHERE id = ?', (post_id,)).fetchone()
    assert row['title'] == 'Only Title'
    assert row['body'] == ''
