from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/')
assert r.status_code == 200
assert b'No posts' in r.data

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/')
assert r.status_code == 405

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register
r = client.post('/auth/register', data={'username':'u','password':'p'}, follow_redirects=True)
assert r.status_code == 200
# login
r = client.post('/auth/login', data={'username':'u','password':'p'}, follow_redirects=True)
assert r.status_code == 200
# create post
r = client.post('/blog/create', data={'title':'T','body':'B'}, follow_redirects=True)
assert r.status_code == 200
# index
r = client.get('/')
assert r.status_code == 200
assert b'T' in r.data
