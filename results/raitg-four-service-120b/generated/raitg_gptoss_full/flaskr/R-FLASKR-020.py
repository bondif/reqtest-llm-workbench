import os, tempfile
from flaskr import create_app
from flaskr.db import get_db

fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register and login author
assert client.post('/auth/register', data={'username': 'alice', 'password': 'a'}).status_code == 302
assert client.post('/auth/login', data={'username': 'alice', 'password': 'a'}).status_code == 302
# create a post
resp = client.post('/create', data={'title': 't', 'body': 'b'})
assert resp.status_code == 302
# fetch post id directly from DB
with app.app_context():
    db = get_db()
    row = db.execute('SELECT id FROM post WHERE title = ?', ('t',)).fetchone()
    post_id = row['id']
# delete as author
resp = client.post(f'/{post_id}/delete')
assert resp.status_code == 302
assert resp.headers['Location'] == '/'
# ensure post removed
with app.app_context():
    db = get_db()
    row = db.execute('SELECT id FROM post WHERE id = ?', (post_id,)).fetchone()
    assert row is None

import os, tempfile
from flaskr import create_app
from flaskr.db import get_db

fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# alice creates a post
assert client.post('/auth/register', data={'username': 'alice', 'password': 'a'}).status_code == 302
assert client.post('/auth/login', data={'username': 'alice', 'password': 'a'}).status_code == 302
assert client.post('/create', data={'title': 't2', 'body': 'b'}).status_code == 302
# get post id
with app.app_context():
    db = get_db()
    post_id = db.execute('SELECT id FROM post WHERE title = ?', ('t2',)).fetchone()['id']
# logout alice
client.get('/auth/logout')
# bob registers and logs in
assert client.post('/auth/register', data={'username': 'bob', 'password': 'b'}).status_code == 302
assert client.post('/auth/login', data={'username': 'bob', 'password': 'b'}).status_code == 302
# bob attempts to delete alice's post
resp = client.post(f'/{post_id}/delete')
assert resp.status_code == 403
# verify post still present
with app.app_context():
    db = get_db()
    row = db.execute('SELECT id FROM post WHERE id = ?', (post_id,)).fetchone()
    assert row is not None

import os, tempfile
from flaskr import create_app

fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register and login
assert client.post('/auth/register', data={'username': 'alice', 'password': 'a'}).status_code == 302
assert client.post('/auth/login', data={'username': 'alice', 'password': 'a'}).status_code == 302
# attempt to delete a non‑existent post id
resp = client.post('/99999/delete')
assert resp.status_code == 404
