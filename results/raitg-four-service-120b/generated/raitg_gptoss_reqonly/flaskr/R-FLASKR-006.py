from app import create_app
import tempfile, os, json
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
payload = {'username': 'alice', 'password': 'secret'}
resp = client.post('/auth/register', data=payload)
assert resp.status_code == 200
assert 'alice' in resp.get_data(as_text=True)


from app import create_app
import tempfile, os
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
payload = {'username': 'bob', 'password': 'pwd'}
client.post('/auth/register', data=payload)
dup_resp = client.post('/auth/register', data=payload)
assert dup_resp.status_code == 200
assert f'User {payload["username"]} is already registered.' in dup_resp.get_data(as_text=True)


from app import create_app
import tempfile, os
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
user1 = {'username': 'charlie', 'password': 'pw1'}
user2 = {'username': 'delta', 'password': 'pw2'}
# first unique registration
r1 = client.post('/auth/register', data=user1)
assert r1.status_code == 200
# second unique registration (different username)
r2 = client.post('/auth/register', data=user2)
assert r2.status_code == 200
# duplicate registration of first user (boundary condition)
r3 = client.post('/auth/register', data=user1)
assert r3.status_code == 200
assert f'User {user1["username"]} is already registered.' in r3.get_data(as_text=True)
