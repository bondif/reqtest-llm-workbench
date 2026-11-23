import os, tempfile, re
from flaskr import create_app
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register and login
client.post('/auth/register', data={'username': 'test', 'password': 'test'})
client.post('/auth/login', data={'username': 'test', 'password': 'test'})
# create a post
resp = client.post('/create', data={'title': 't', 'body': 'b'})
assert resp.status_code == 302
loc = resp.headers['Location']
match = re.search(r'/([0-9]+)/', loc)
assert match is not None
post_id = match.group(1)
# POST delete
del_resp = client.post(f'/{post_id}/delete')
assert del_resp.status_code == 302
assert del_resp.headers['Location'] == '/'

import os, tempfile, re
from flaskr import create_app
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
client.post('/auth/register', data={'username': 'test', 'password': 'test'})
client.post('/auth/login', data={'username': 'test', 'password': 'test'})
resp = client.post('/create', data={'title': 't', 'body': 'b'})
assert resp.status_code == 302
loc = resp.headers['Location']
match = re.search(r'/([0-9]+)/', loc)
assert match is not None
post_id = match.group(1)
# GET delete (should be rejected)
get_resp = client.get(f'/{post_id}/delete')
assert get_resp.status_code == 405

import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
client.post('/auth/register', data={'username': 'test', 'password': 'test'})
client.post('/auth/login', data={'username': 'test', 'password': 'test'})
# GET delete on a non‑existent high id
resp = client.get('/99999/delete')
assert resp.status_code == 405
