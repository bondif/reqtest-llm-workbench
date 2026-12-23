import tempfile, os
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# Register user
r = client.post('/auth/register', data={'username': 'user1', 'password': 'pass1'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
# Login
r = client.post('/auth/login', data={'username': 'user1', 'password': 'pass1'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
# Ensure session cookie exists
cookies = client.cookie_jar
assert any(c.name == 'session' for c in cookies)
# Logout
r = client.get('/auth/logout')
assert r.status_code == 302
assert r.headers['Location'] == '/'
# Session cookie should be cleared
cookies = client.cookie_jar
assert not any(c.name == 'session' for c in cookies)

import tempfile, os
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# Attempt POST logout
r = client.post('/auth/logout')
assert r.status_code == 405

import tempfile, os
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# Logout without login
r = client.get('/auth/logout')
assert r.status_code == 302
assert r.headers['Location'] == '/'
