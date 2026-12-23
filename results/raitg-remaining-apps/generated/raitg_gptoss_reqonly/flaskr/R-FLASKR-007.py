from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/auth/login')
assert r.status_code == 200
assert b'<form' in r.data
assert b'action="/auth/login"' in r.data
assert b'name="username"' in r.data
assert b'name="password"' in r.data

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/login')
assert r.status_code == 405

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/auth/login')
assert r.status_code == 200
assert r.data.count(b'<input') == 2
