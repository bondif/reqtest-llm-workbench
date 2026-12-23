from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
client.post('/auth/register', data={'username':'u1','password':'p1'})
client.post('/auth/login', data={'username':'u1','password':'p1'})
r = client.post('/create', data={'title':'Hello','body':'World'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
client.post('/auth/register', data={'username':'u2','password':'p2'})
client.post('/auth/login', data={'username':'u2','password':'p2'})
r = client.post('/create', data={'body':'No title'})
assert r.status_code == 200
assert b'Title is required.' in r.data

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
client.post('/auth/register', data={'username':'u3','password':'p3'})
client.post('/auth/login', data={'username':'u3','password':'p3'})
r = client.post('/create', data={'title':'','body':'Empty title'})
assert r.status_code == 200
assert b'Title is required.' in r.data
