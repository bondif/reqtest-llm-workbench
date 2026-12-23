import tempfile, os
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
client.post('/auth/register', data={'username': 'user1', 'password': 'pass'})
client.post('/auth/login', data={'username': 'user1', 'password': 'pass'})
r = client.post('/post/create', data={'title': 'Test', 'body': 'Body'})
assert r.status_code == 302
post_id = int(r.headers['Location'].split('/')[-1])
r = client.get(f'/post/{post_id}/update')
assert r.status_code == 200

import tempfile, os
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
client.post('/auth/register', data={'username': 'user2', 'password': 'pass'})
client.post('/auth/login', data={'username': 'user2', 'password': 'pass'})
nonexistent_id = 9999
r = client.get(f'/post/{nonexistent_id}/update')
assert r.status_code == 404
r = client.post(f'/post/{nonexistent_id}/delete')
assert r.status_code == 404

import tempfile, os
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
client.post('/auth/register', data={'username': 'user3', 'password': 'pass'})
client.post('/auth/login', data={'username': 'user3', 'password': 'pass'})
r = client.post('/post/create', data={'title': 'Boundary', 'body': 'Body'})
assert r.status_code == 302
post_id = int(r.headers['Location'].split('/')[-1])
boundary_id = post_id + 1
r = client.get(f'/post/{boundary_id}/update')
assert r.status_code == 404
