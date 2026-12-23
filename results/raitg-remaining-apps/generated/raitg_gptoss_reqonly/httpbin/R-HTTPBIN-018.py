from httpbin.core import app
import base64
client = app.test_client()
user = 'user'
passwd = 'pass'
auth = base64.b64encode(f'{user}:{passwd}'.encode()).decode()
headers = {'Authorization': f'Basic {auth}'}
r = client.get(f'/basic-auth/{user}/{passwd}', headers=headers)
assert r.status_code == 200
assert r.json() == {"authenticated": True, "user": user}

from httpbin.core import app
import base64
client = app.test_client()
user = 'user'
passwd = 'wrong'
auth = base64.b64encode(f'{user}:{passwd}'.encode()).decode()
headers = {'Authorization': f'Basic {auth}'}
r = client.get(f'/basic-auth/{user}/pass', headers=headers)
assert r.status_code == 401

from httpbin.core import app
import base64
client = app.test_client()
user = 'user'
passwd = ''
auth = base64.b64encode(f'{user}:{passwd}'.encode()).decode()
headers = {'Authorization': f'Basic {auth}'}
r = client.get(f'/basic-auth/{user}/', headers=headers)
assert r.status_code == 200
assert r.json() == {"authenticated": True, "user": user}
