from flaskr import create_app
import tempfile, os
from flaskr.db import get_db

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# register
r = client.post('/auth/register', data={'username': 'u1', 'password': 'p1'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

# login
r = client.post('/auth/login', data={'username': 'u1', 'password': 'p1'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

# create post
r = client.post('/create', data={'title': 't', 'body': 'b'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

# get post id
with app.app_context():
    db = get_db()
    row = db.execute('SELECT id FROM post ORDER BY id DESC LIMIT 1').fetchone()
    post_id = row['id']

# delete via POST
r = client.post(f'/{post_id}/delete')
assert r.status_code == 302
assert r.headers['Location'] == '/'

# verify deletion
with app.app_context():
    db = get_db()
    row = db.execute('SELECT * FROM post WHERE id = ?', (post_id,)).fetchone()
    assert row is None

from flaskr import create_app
import tempfile, os
from flaskr.db import get_db

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# register
r = client.post('/auth/register', data={'username': 'u2', 'password': 'p2'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

# login
r = client.post('/auth/login', data={'username': 'u2', 'password': 'p2'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

# create post
r = client.post('/create', data={'title': 't', 'body': 'b'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

# get post id
with app.app_context():
    db = get_db()
    row = db.execute('SELECT id FROM post ORDER BY id DESC LIMIT 1').fetchone()
    post_id = row['id']

# logout
r = client.get('/auth/logout')
assert r.status_code == 302
assert r.headers['Location'] == '/'

# GET delete (should be 405)
r = client.get(f'/{post_id}/delete')
assert r.status_code == 405

from flaskr import create_app
import tempfile, os
from flaskr.db import get_db

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# register
r = client.post('/auth/register', data={'username': 'u3', 'password': 'p3'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

# login
r = client.post('/auth/login', data={'username': 'u3', 'password': 'p3'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

# create post
r = client.post('/create', data={'title': 't', 'body': 'b'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

# get post id
with app.app_context():
    db = get_db()
    row = db.execute('SELECT id FROM post ORDER BY id DESC LIMIT 1').fetchone()
    post_id = row['id']

# GET delete while logged in (should be 405)
r = client.get(f'/{post_id}/delete')
assert r.status_code == 405
