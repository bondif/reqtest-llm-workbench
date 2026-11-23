import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
# initialize schema
with app.app_context():
    app.cli.invoke(app.cli.commands['init-db'])
client = app.test_client()
resp = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert resp.status_code == 302
assert resp.headers.get('Location') == '/auth/login'

import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    app.cli.invoke(app.cli.commands['init-db'])
client = app.test_client()
resp = client.post('/auth/register', data={'username': '', 'password': 'secret'})
assert resp.status_code == 200
assert b'Username is required.' in resp.data

import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    app.cli.invoke(app.cli.commands['init-db'])
client = app.test_client()
resp = client.post('/auth/register', data={'username': 'x', 'password': 'y'})
assert resp.status_code == 302
assert resp.headers.get('Location') == '/auth/login'
