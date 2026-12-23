from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/auth/register')
assert r.status_code == 200
assert r.headers['Content-Type'] == 'text/html; charset=utf-8'
data = r.data.decode('utf-8')
assert 'name="username"' in data
assert 'name="password"' in data


from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.delete('/auth/register')
assert r.status_code == 405


from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/auth/register')
data = r.data.decode('utf-8')
assert data.count('name="username"') == 1
assert data.count('name="password"') == 1
