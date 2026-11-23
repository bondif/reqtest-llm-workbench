import os, tempfile
from flaskr import create_app
from flaskr.db import get_db

fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register alice
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
# login alice
r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
# create a post
r = client.post('/create', data={'title': 't', 'body': 'b'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
# fetch post id
with app.app_context():
    post = get_db().execute('SELECT id FROM post ORDER BY id DESC LIMIT 1').fetchone()
    post_id = post['id']
# delete the post as author
r = client.post(f'/{post_id}/delete')
assert r.status_code == 302
assert r.headers['Location'] == '/'
# verify row removed
with app.app_context():
    row = get_db().execute('SELECT id FROM post WHERE id = ?', (post_id,)).fetchone()
    assert row is None

import os, tempfile
from flaskr import create_app
from flaskr.db import get_db

fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register alice and bob
for u in [('alice', 'a'), ('bob', 'b')]:
    r = client.post('/auth/register', data={'username': u[0], 'password': u[1]})
    assert r.status_code == 302
# login alice and create a post
r = client.post('/auth/login', data={'username': 'alice', 'password': 'a'})
assert r.status_code == 302
r = client.post('/create', data={'title': 't', 'body': 'b'})
assert r.status_code == 302
with app.app_context():
    post_id = get_db().execute('SELECT id FROM post ORDER BY id DESC LIMIT 1').fetchone()['id']
# logout alice (clear session) and login bob
client.get('/auth/logout')
r = client.post('/auth/login', data={'username': 'bob', 'password': 'b'})
assert r.status_code == 302
# bob attempts to delete alice's post
r = client.post(f'/{post_id}/delete')
assert r.status_code == 403
# verify post still exists
with app.app_context():
    row = get_db().execute('SELECT id FROM post WHERE id = ?', (post_id,)).fetchone()
    assert row is not None

import os, tempfile
from flaskr import create_app

fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register and login alice
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
# attempt to delete a post that does not exist
r = client.post('/9999/delete')
assert r.status_code == 404
