from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/register', data={'username': 'user1', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
r = client.post('/auth/login', data={'username': 'user1', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/register', data={'username': 'user2', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
r = client.post('/auth/login', data={'username': 'user2', 'password': 'wrong'})
assert r.status_code == 200
assert b'Incorrect password.' in r.data

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/register', data={'username': 'user3', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
r = client.post('/auth/login', data={'username': 'user3', 'password': 'secre'})
assert r.status_code == 200
assert b'Incorrect password.' in r.data
