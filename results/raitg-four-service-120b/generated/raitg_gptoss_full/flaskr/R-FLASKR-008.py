import os, tempfile
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)

app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register a known user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'wonderland'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
# perform login
r = client.post('/auth/login', data={'username': 'alice', 'password': 'wonderland'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
with client.session_transaction() as sess:
    assert 'user_id' in sess
    assert isinstance(sess['user_id'], int)
    assert sess['user_id'] > 0

import os, tempfile
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)

app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register a known user
r = client.post('/auth/register', data={'username': 'bob', 'password': 'builder'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
# attempt login with wrong password
r = client.post('/auth/login', data={'username': 'bob', 'password': 'wrongpwd'})
assert r.status_code == 200
assert b'Incorrect password.' in r.data
with client.session_transaction() as sess:
    assert 'user_id' not in sess

import os, tempfile
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)

app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register a known user
r = client.post('/auth/register', data={'username': 'carol', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
# attempt login with empty password
r = client.post('/auth/login', data={'username': 'carol', 'password': ''})
assert r.status_code == 200
assert b'Incorrect password.' in r.data
with client.session_transaction() as sess:
    assert 'user_id' not in sess
