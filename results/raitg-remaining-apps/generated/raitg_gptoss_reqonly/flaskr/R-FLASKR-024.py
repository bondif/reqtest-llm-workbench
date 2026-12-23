from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
r = client.post('/post/new', data={'title': 'Test', 'body': 'Hello', 'tags': ''})
assert r.status_code == 302
r = client.get('/')
assert r.status_code == 200
assert b'alice' in r.data
assert r.data.count(b'alice') == 1

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/nonexistent')
assert r.status_code == 404

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/')
assert r.status_code == 200
assert b'No posts yet.' in r.data
