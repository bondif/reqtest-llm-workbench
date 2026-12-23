from flaskr import create_app
import tempfile, os
from flaskr import db

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
db.init_app(app)
with app.app_context():
    db.init_db()
client = app.test_client()
# register
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
# login
r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

from flaskr import create_app
import tempfile, os
from flaskr import db

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
db.init_app(app)
with app.app_context():
    db.init_db()
client = app.test_client()
# register
r = client.post('/auth/register', data={'username': 'bob', 'password': 'mypassword'})
assert r.status_code == 302
# login wrong
r = client.post('/auth/login', data={'username': 'bob', 'password': 'wrongpass'})
assert r.status_code == 200
assert b'Incorrect password.' in r.data

from flaskr import create_app
import tempfile, os
from flaskr import db

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
db.init_app(app)
with app.app_context():
    db.init_db()
client = app.test_client()
# register
r = client.post('/auth/register', data={'username': 'carol', 'password': 'pass123'})
assert r.status_code == 302
# login empty password
r = client.post('/auth/login', data={'username': 'carol', 'password': ''})
assert r.status_code == 200
assert b'Incorrect password.' in r.data
assert b'Incorrect username.' not in r.data
