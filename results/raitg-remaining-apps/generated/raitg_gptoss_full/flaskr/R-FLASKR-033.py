from flaskr import create_app
import tempfile, os, uuid
from flaskr.db import get_db

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

username = f'user_{uuid.uuid4().hex[:8]}'
client.post('/auth/register', data={'username': username, 'password': 'pass'})
client.post('/auth/login', data={'username': username, 'password': 'pass'})

title = 'Test Title'
body = 'Test Body'
client.post('/blog/create', data={'title': title, 'body': body})

with app.app_context():
    db = get_db()
    post = db.execute('SELECT id FROM post WHERE title = ?', (title,)).fetchone()
    post_id = post['id']

r = client.get(f'/{post_id}/update')
assert r.status_code == 200
assert title.encode() in r.data
assert body.encode() in r.data

from flaskr import create_app
import tempfile, os, uuid
from flaskr.db import get_db

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# user1
u1 = f'u1_{uuid.uuid4().hex[:8]}'
client.post('/auth/register', data={'username': u1, 'password': 'pass'})
client.post('/auth/login', data={'username': u1, 'password': 'pass'})

# user2
u2 = f'u2_{uuid.uuid4().hex[:8]}'
client.post('/auth/register', data={'username': u2, 'password': 'pass'})
client.post('/auth/login', data={'username': u2, 'password': 'pass'})

title = 'Other Post'
body = 'Other Body'
client.post('/blog/create', data={'title': title, 'body': body})

with app.app_context():
    db = get_db()
    post = db.execute('SELECT id FROM post WHERE title = ?', (title,)).fetchone()
    post_id = post['id']

# user1 attempts to update
client.post('/auth/login', data={'username': u1, 'password': 'pass'})
r = client.get(f'/{post_id}/update')
assert r.status_code == 403

from flaskr import create_app
import tempfile, os, uuid
from flaskr.db import get_db

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

username = f'user_{uuid.uuid4().hex[:8]}'
client.post('/auth/register', data={'username': username, 'password': 'pass'})
client.post('/auth/login', data={'username': username, 'password': 'pass'})

title = 'Boundary Title'
body = ''
client.post('/blog/create', data={'title': title, 'body': body})

with app.app_context():
    db = get_db()
    post = db.execute('SELECT id FROM post WHERE title = ?', (title,)).fetchone()
    post_id = post['id']

r = client.get(f'/{post_id}/update')
assert r.status_code == 200
assert title.encode() in r.data
assert b'<textarea name="body"></textarea>' in r.data or b'<textarea name="body">' in r.data
