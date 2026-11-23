import os, tempfile
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)

app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# register and login author
client.post('/auth/register', data={'username': 'author', 'password': 'pw'})
client.post('/auth/login', data={'username': 'author', 'password': 'pw'})

# create a post
resp = client.post('/create', data={'title': 't', 'body': 'b'})
assert resp.status_code == 302
post_id = resp.headers['Location'].strip('/')

# delete the post
del_resp = client.post(f'/{post_id}/delete')
assert del_resp.status_code == 302
assert del_resp.headers['Location'] == '/'

# verify post no longer exists
get_resp = client.get(f'/{post_id}')
assert get_resp.status_code == 404

import os, tempfile
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)

app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# author creates a post
client.post('/auth/register', data={'username': 'author', 'password': 'pw'})
client.post('/auth/login', data={'username': 'author', 'password': 'pw'})
resp = client.post('/create', data={'title': 't', 'body': 'b'})
post_id = resp.headers['Location'].strip('/')

# login as a different user
client.post('/auth/register', data={'username': 'intruder', 'password': 'pw'})
client.post('/auth/login', data={'username': 'intruder', 'password': 'pw'})

# attempt to delete the author's post
del_resp = client.post(f'/{post_id}/delete')
assert del_resp.status_code == 403
assert del_resp.headers.get('Location') is None or del_resp.headers.get('Location') != '/'

import os, tempfile
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)

app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

client.post('/auth/register', data={'username': 'author', 'password': 'pw'})
client.post('/auth/login', data={'username': 'author', 'password': 'pw'})
resp = client.post('/create', data={'title': 'only', 'body': 'b'})
assert resp.status_code == 302
post_id = resp.headers['Location'].strip('/')
assert post_id == '1'

# delete the only post
del_resp = client.post(f'/{post_id}/delete')
assert del_resp.status_code == 302
assert del_resp.headers['Location'] == '/'

# home page must not contain the title
home = client.get('/')
assert home.status_code == 200
assert b'only' not in home.data
