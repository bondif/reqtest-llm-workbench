from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
# login with correct case
r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register user
client.post('/auth/register', data={'username': 'bob', 'password': 'secret'})
# login with wrong password
r = client.post('/auth/login', data={'username': 'bob', 'password': 'wrong'})
assert r.status_code == 200
assert b'Incorrect password.' in r.data

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register user
client.post('/auth/register', data={'username': 'carol', 'password': 'secret'})
# login with different case
r = client.post('/auth/login', data={'username': 'Carol', 'password': 'secret'})
assert r.status_code == 200
assert b'Incorrect username.' in r.data
