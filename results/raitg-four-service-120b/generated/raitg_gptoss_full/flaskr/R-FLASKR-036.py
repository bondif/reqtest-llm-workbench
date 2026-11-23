import os, tempfile
from app import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# register user Alice
r = client.post('/auth/register', data={'username': 'Alice', 'password': 'secret'})
assert r.status_code == 302
assert r.headers.get('Location') == '/auth/login'

# login with exact case
r = client.post('/auth/login', data={'username': 'Alice', 'password': 'secret'})
assert r.status_code == 302
assert r.headers.get('Location') == '/'

os.unlink(db_path)

import os, tempfile
from app import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# register user Alice
r = client.post('/auth/register', data={'username': 'Alice', 'password': 'secret'})
assert r.status_code == 302

# attempt login with wrong case
r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 200
assert b'Incorrect username.' in r.data

os.unlink(db_path)

import os, tempfile
from app import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# register Bob (capital B)
r = client.post('/auth/register', data={'username': 'Bob', 'password': 'pwd1'})
assert r.status_code == 302
# register bob (lowercase)
r = client.post('/auth/register', data={'username': 'bob', 'password': 'pwd2'})
assert r.status_code == 302

# successful login for Bob
r = client.post('/auth/login', data={'username': 'Bob', 'password': 'pwd1'})
assert r.status_code == 302 and r.headers.get('Location') == '/'
# successful login for bob
r = client.post('/auth/login', data={'username': 'bob', 'password': 'pwd2'})
assert r.status_code == 302 and r.headers.get('Location') == '/'
# wrong password for Bob (using bob's password)
r = client.post('/auth/login', data={'username': 'Bob', 'password': 'pwd2'})
assert r.status_code == 200
assert b'Incorrect password.' in r.data
# wrong password for bob (using Bob's password)
r = client.post('/auth/login', data={'username': 'bob', 'password': 'pwd1'})
assert r.status_code == 200
assert b'Incorrect password.' in r.data

os.unlink(db_path)
