from flaskr import create_app
import tempfile, os
from flask.sessions import SecureCookieSessionInterface
import itsdangerous

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path, 'SECRET_KEY': 'super-secret-key'})
client = app.test_client()

# Register user
client.post('/auth/register', data={'username': 'alice', 'password': 'alicepw'})

# Login
client.post('/auth/login', data={'username': 'alice', 'password': 'alicepw'})

# Get session cookie
cookie = client.cookie_jar._cookies['localhost.local']['/']['session'].value

# Load cookie
serializer = SecureCookieSessionInterface().get_signing_serializer(app)
data = serializer.loads(cookie)

assert 'user_id' in data
assert data['user_id'] is not None

from flaskr import create_app
import tempfile, os
from flask.sessions import SecureCookieSessionInterface
import itsdangerous

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path, 'SECRET_KEY': 'super-secret-key'})
client = app.test_client()

# Register and login
client.post('/auth/register', data={'username': 'bob', 'password': 'bobpw'})
client.post('/auth/login', data={'username': 'bob', 'password': 'bobpw'})

# Get session cookie
cookie = client.cookie_jar._cookies['localhost.local']['/']['session'].value

# Tamper cookie
tampered = cookie[:-1] + ('a' if cookie[-1] != 'a' else 'b')

serializer = SecureCookieSessionInterface().get_signing_serializer(app)
try:
    serializer.loads(tampered)
    assert False, "Tampered cookie should not load"
except itsdangerous.BadSignature:
    pass

from flaskr import create_app
import tempfile, os
from flask.sessions import SecureCookieSessionInterface

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path, 'SECRET_KEY': 'super-secret-key'})
client = app.test_client()

# Set session with one key
with client.session_transaction() as sess:
    sess['foo'] = 'bar'

# Make a request to trigger cookie
client.get('/')

# Get session cookie
cookie = client.cookie_jar._cookies['localhost.local']['/']['session'].value

serializer = SecureCookieSessionInterface().get_signing_serializer(app)
data = serializer.loads(cookie)

assert data['foo'] == 'bar'
