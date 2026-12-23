from flaskr import create_app
import tempfile, os
from flaskr.db import init_db

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    init_db()
client = app.test_client()

# register
r = client.post('/auth/register', data={'username': 'user1', 'password': 'pass'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

# login
r = client.post('/auth/login', data={'username': 'user1', 'password': 'pass'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

# access create
r = client.get('/create')
assert r.status_code == 200

from flaskr import create_app
import tempfile, os
from flaskr.db import init_db

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    init_db()
client = app.test_client()

r = client.get('/create')
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

from flaskr import create_app
import tempfile, os
from flaskr.db import init_db

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    init_db()
client = app.test_client()

r = client.get('/create')
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
assert '?' not in r.headers['Location']
