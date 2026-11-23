import os, tempfile
from flaskr import create_app, db
from itsdangerous import URLSafeTimedSerializer, BadSignature

fd, db_path = tempfile.mkstemp()
os.close(fd)

app = create_app({'TESTING': True, 'DATABASE': db_path, 'SECRET_KEY': 'test-secret'})
with app.app_context():
    db.init_db()
client = app.test_client()
# register user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'wonderland'})
assert r.status_code == 302
# login user
r = client.post('/auth/login', data={'username': 'alice', 'password': 'wonderland'})
assert r.status_code == 302
# get session cookie
cookie = next((c for c in client.cookie_jar if c.name == 'session'), None)
assert cookie is not None
# decode using correct secret
serializer = URLSafeTimedSerializer('test-secret', salt='cookie-session')
data = serializer.loads(cookie.value)
assert isinstance(data, dict)
assert data.get('user_id') == 1

import os, tempfile
from flaskr import create_app, db
from itsdangerous import URLSafeTimedSerializer, BadSignature

fd, db_path = tempfile.mkstemp()
os.close(fd)

app = create_app({'TESTING': True, 'DATABASE': db_path, 'SECRET_KEY': 'correct-secret'})
with app.app_context():
    db.init_db()
client = app.test_client()
client.post('/auth/register', data={'username': 'bob', 'password': 'builder'})
client.post('/auth/login', data={'username': 'bob', 'password': 'builder'})
cookie = next((c for c in client.cookie_jar if c.name == 'session'), None)
assert cookie is not None
serializer = URLSafeTimedSerializer('wrong-secret', salt='cookie-session')
try:
    serializer.loads(cookie.value)
    assert False, "BadSignature not raised"
except BadSignature:
    pass

import os, tempfile
from flaskr import create_app, db
from itsdangerous import URLSafeTimedSerializer

def run(secret):
    fd, db_path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': db_path, 'SECRET_KEY': secret})
    with app.app_context():
        db.init_db()
    client = app.test_client()
    username = f'user_{secret}'
    client.post('/auth/register', data={'username': username, 'password': 'pwd'})
    client.post('/auth/login', data={'username': username, 'password': 'pwd'})
    cookie = next((c for c in client.cookie_jar if c.name == 'session'), None)
    assert cookie is not None
    return cookie.value

cookie_a = run('a')
cookie_b = run('b')
assert cookie_a != cookie_b
serializer = URLSafeTimedSerializer('a', salt='cookie-session')
data = serializer.loads(cookie_a)
assert data.get('user_id') == 1
