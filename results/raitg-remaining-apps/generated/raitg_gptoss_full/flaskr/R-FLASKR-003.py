from flaskr import create_app
from flaskr.db import init_db, get_db
import tempfile, os

fd, path = tempfile.mkstemp()
os.close(fd)

app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

with app.app_context():
    init_db()

# Register new user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

# Verify user stored
with app.app_context():
    db = get_db()
    user = db.execute('SELECT * FROM user WHERE username = ?', ('alice',)).fetchone()
    assert user is not None
    assert user['username'] == 'alice'
    assert user['password'] != 'secret'


from flaskr import create_app
from flaskr.db import init_db
import tempfile, os

fd, path = tempfile.mkstemp()
os.close(fd)

app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

with app.app_context():
    init_db()

# Attempt register with empty username
r = client.post('/auth/register', data={'username': '', 'password': 'secret'})
assert r.status_code == 200
assert b'Username is required.' in r.data


from flaskr import create_app
from flaskr.db import init_db
import tempfile, os

fd, path = tempfile.mkstemp()
os.close(fd)

app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

with app.app_context():
    init_db()

# Register first user
r1 = client.post('/auth/register', data={'username': 'bob', 'password': 'secret'})
assert r1.status_code == 302

# Attempt duplicate
r2 = client.post('/auth/register', data={'username': 'bob', 'password': 'another'})
assert r2.status_code == 200
assert b'User bob is already registered.' in r2.data
