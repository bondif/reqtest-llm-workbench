from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
client.post('/auth/register', data={'username': 'author', 'password': 'pass'}, follow_redirects=True)
client.post('/auth/login', data={'username': 'author', 'password': 'pass'}, follow_redirects=True)
client.post('/post', data={'title': 't', 'content': 'c'}, follow_redirects=True)
r = client.get('/1/update')
assert r.status_code == 200

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
client.post('/auth/register', data={'username': 'author', 'password': 'pass'}, follow_redirects=True)
client.post('/auth/login', data={'username': 'author', 'password': 'pass'}, follow_redirects=True)
client.post('/post', data={'title': 't', 'content': 'c'}, follow_redirects=True)
client.post('/auth/register', data={'username': 'other', 'password': 'pass'}, follow_redirects=True)
client.post('/auth/login', data={'username': 'other', 'password': 'pass'}, follow_redirects=True)
r = client.get('/1/update')
assert r.status_code == 403

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
client.post('/auth/register', data={'username': 'author', 'password': 'pass'}, follow_redirects=True)
client.post('/auth/login', data={'username': 'author', 'password': 'pass'}, follow_redirects=True)
client.post('/post', data={'title': 't', 'content': 'c'}, follow_redirects=True)
r = client.get('/9999/update')
assert r.status_code == 404
