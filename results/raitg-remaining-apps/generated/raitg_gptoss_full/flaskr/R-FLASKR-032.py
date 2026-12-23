from flaskr import create_app
from flaskr.db import init_db
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
with app.app_context():
    init_db()
client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
client.post('/blog/create', data={'title': 'Hello', 'body': 'world'}, follow_redirects=True)
r = client.get('/')
assert r.status_code == 200
assert b'alice' in r.data

from flaskr import create_app
from flaskr.db import init_db
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
with app.app_context():
    init_db()
client.post('/auth/register', data={'username': 'bob', 'password': 'secret'})
client.post('/auth/login', data={'username': 'bob', 'password': 'secret'})
r = client.get('/')
assert r.status_code == 200
assert b'bob' not in r.data

from flaskr import create_app
from flaskr.db import init_db
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
with app.app_context():
    init_db()
client.post('/auth/register', data={'username': 'carol', 'password': 'secret'})
client.post('/auth/login', data={'username': 'carol', 'password': 'secret'})
client.post('/blog/create', data={'title': 'First', 'body': 'one'}, follow_redirects=True)
client.post('/blog/create', data={'title': 'Second', 'body': 'two'}, follow_redirects=True)
r = client.get('/')
assert r.status_code == 200
assert r.data.count(b'carol') == 2
