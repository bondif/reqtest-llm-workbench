import tempfile, os
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
# login
client.post('/auth/login', data={'username': 'u', 'password': 'p'})
# create post
r = client.post('/create', data={'title': 't', 'body': 'b'})
# get post id from redirect location
post_id = int(r.headers['Location'].split('/')[-1])
# delete
r = client.post(f'/{post_id}/delete')
assert r.status_code == 302
assert r.headers['Location'] == '/'
# verify post deleted
r = client.get(f'/{post_id}')
assert r.status_code == 404

import tempfile, os
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register and create post
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})
r = client.post('/create', data={'title': 't', 'body': 'b'})
post_id = int(r.headers['Location'].split('/')[-1])
# logout
client.get('/auth/logout')
# attempt delete
r = client.post(f'/{post_id}/delete')
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

import tempfile, os
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register and login
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})
# create post
r = client.post('/create', data={'title': 't', 'body': 'b'})
post_id = int(r.headers['Location'].split('/')[-1])
# delete non-existent id
r = client.post(f'/{post_id+1}/delete')
assert r.status_code == 404
