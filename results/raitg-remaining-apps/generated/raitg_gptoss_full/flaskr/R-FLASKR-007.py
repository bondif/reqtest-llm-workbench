import os, tempfile
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/auth/login')
assert r.status_code == 200
assert b'Login' in r.data
assert b'username' in r.data
assert b'password' in r.data


import os, tempfile
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/auth/login/')
assert r.status_code == 404


import os, tempfile
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/auth/login')
assert r.status_code == 200
assert b'method=\"post\"' in r.data
