from flaskr import create_app
from flaskr.db import get_db
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register
client.post('/auth/register', data={'username': 'user', 'password': 'pass'})
# login
client.post('/auth/login', data={'username': 'user', 'password': 'pass'})
# create post
client.post('/create', data={'title': 'Hello', 'body': 'World'})
# get post id
with app.app_context():
    db = get_db()
    row = db.execute('SELECT id FROM post WHERE title = ?', ('Hello',)).fetchone()
    post_id = row['id']
# delete
r = client.post(f'/{post_id}/delete')
assert r.status_code == 302
assert r.headers['Location'] == '/'
# verify deletion
with app.app_context():
    db = get_db()
    row = db.execute('SELECT * FROM post WHERE id = ?', (post_id,)).fetchone()
    assert row is None

from flaskr import create_app
from flaskr.db import get_db
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# user1 register & login
client.post('/auth/register', data={'username': 'user1', 'password': 'pass'})
client.post('/auth/login', data={'username': 'user1', 'password': 'pass'})
# create post
client.post('/create', data={'title': 'Hello', 'body': 'World'})
# get post id
with app.app_context():
    db = get_db()
    row = db.execute('SELECT id FROM post WHERE title = ?', ('Hello',)).fetchone()
    post_id = row['id']
# logout user1
client.get('/auth/logout')
# user2 register & login
client.post('/auth/register', data={'username': 'user2', 'password': 'pass'})
client.post('/auth/login', data={'username': 'user2', 'password': 'pass'})
# attempt delete
r = client.post(f'/{post_id}/delete')
assert r.status_code == 403
# verify post still exists
with app.app_context():
    db = get_db()
    row = db.execute('SELECT * FROM post WHERE id = ?', (post_id,)).fetchone()
    assert row is not None

from flaskr import create_app
from flaskr.db import get_db
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register & login
client.post('/auth/register', data={'username': 'user', 'password': 'pass'})
client.post('/auth/login', data={'username': 'user', 'password': 'pass'})
# create post
client.post('/create', data={'title': 'Hello', 'body': 'World'})
# get post id
with app.app_context():
    db = get_db()
    row = db.execute('SELECT id FROM post WHERE title = ?', ('Hello',)).fetchone()
    post_id = row['id']
# attempt delete with non-existent id
r = client.post(f'/{post_id+1}/delete')
assert r.status_code == 404
# verify original post still exists
with app.app_context():
    db = get_db()
    row = db.execute('SELECT * FROM post WHERE id = ?', (post_id,)).fetchone()
    assert row is not None
