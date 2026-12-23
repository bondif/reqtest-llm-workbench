from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/auth/register')
assert r.status_code == 200
assert r.headers['Content-Type'].startswith('text/html')
data = r.data.decode('utf-8')
assert '<form' in data
assert 'method="post"' in data
assert 'action="/auth/register"' in data
assert 'name="username"' in data
assert 'name="password"' in data
assert 'name="email"' in data


from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/auth/register/')
assert r.status_code == 404


from flaskr import create_app
import tempfile, os, re
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/auth/register')
assert r.status_code == 200
data = r.data.decode('utf-8')
inputs = re.findall(r'<input[^>]*name="[^"]+"', data)
assert len(inputs) == 3
