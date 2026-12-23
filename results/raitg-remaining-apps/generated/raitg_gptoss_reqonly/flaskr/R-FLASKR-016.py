from flaskr import create_app, init_db
import tempfile, os
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    init_db()
client = app.test_client()
r = client.post('/create', data={'title': 'Test Post', 'content': 'Some content'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

from flaskr import create_app, init_db
import tempfile, os
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    init_db()
client = app.test_client()
r = client.post('/create', data={'content': 'Some content'})
assert r.status_code == 200
assert b'Title is required.' in r.data

from flaskr import create_app, init_db
import tempfile, os
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    init_db()
client = app.test_client()
r = client.post('/create', data={'title': '', 'content': 'Some content'})
assert r.status_code == 200
assert b'Title is required.' in r.data
