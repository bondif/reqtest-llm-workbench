import base64
from httpbin.core import app

client = app.test_client()

user = 'user@example'
passwd = 'p@ss!word'
creds = base64.b64encode(f'{user}:{passwd}'.encode()).decode()

r = client.get(
    '/basic-auth/user%40example/p%40ss%21word',
    headers={'Authorization': f'Basic {creds}'}
)
assert r.status_code == 200
data = r.get_json()
assert data['authenticated'] == True
assert data['user'] == 'user@example'

def test_basic_auth_url_encoded_special_chars_positive():
    client = app.test_client()
    user = 'user@example'
    passwd = 'p@ss!word'
    creds = base64.b64encode(f'{user}:{passwd}'.encode()).decode()
    r = client.get(
        '/basic-auth/user%40example/p%40ss%21word',
        headers={'Authorization': f'Basic {creds}'}
    )
    assert r.status_code == 200
    data = r.get_json()
    assert data['authenticated'] == True
    assert data['user'] == 'user@example'


import base64
from httpbin.core import app

client = app.test_client()

passwd = 'p@ss!word'
creds = base64.b64encode(f'wronguser:{passwd}'.encode()).decode()

r = client.get(
    '/basic-auth/user%40example/p%40ss%21word',
    headers={'Authorization': f'Basic {creds}'}
)
assert r.status_code == 401
assert 'WWW-Authenticate' in r.headers

def test_basic_auth_wrong_credentials_returns_401():
    client = app.test_client()
    passwd = 'p@ss!word'
    creds = base64.b64encode(f'wronguser:{passwd}'.encode()).decode()
    r = client.get(
        '/basic-auth/user%40example/p%40ss%21word',
        headers={'Authorization': f'Basic {creds}'}
    )
    assert r.status_code == 401
    assert 'WWW-Authenticate' in r.headers


import base64
from httpbin.core import app

client = app.test_client()

user = 'user name'
passwd = 'pass word'
creds = base64.b64encode(f'{user}:{passwd}'.encode()).decode()

r = client.get(
    '/basic-auth/user%20name/pass%20word',
    headers={'Authorization': f'Basic {creds}'}
)
assert r.status_code == 200
data = r.get_json()
assert data['authenticated'] == True
assert data['user'] == 'user name'

def test_basic_auth_space_encoded_as_plus_boundary():
    client = app.test_client()
    user = 'user name'
    passwd = 'pass word'
    creds = base64.b64encode(f'{user}:{passwd}'.encode()).decode()
    r = client.get(
        '/basic-auth/user%20name/pass%20word',
        headers={'Authorization': f'Basic {creds}'}
    )
    assert r.status_code == 200
    data = r.get_json()
    assert data['authenticated'] == True
    assert data['user'] == 'user name'


from httpbin.core import app

client = app.test_client()

r = client.get('/basic-auth/user/passwd')
assert r.status_code == 401
assert 'WWW-Authenticate' in r.headers

def test_basic_auth_no_auth_header_returns_401():
    client = app.test_client()
    r = client.get('/basic-auth/user/passwd')
    assert r.status_code == 401
    assert 'WWW-Authenticate' in r.headers


import base64
from httpbin.core import app

client = app.test_client()

user = 'user@host'
wrong_passwd = 'wrong'
creds = base64.b64encode(f'{user}:{wrong_passwd}'.encode()).decode()

r = client.get(
    '/basic-auth/user%40host/secret',
    headers={'Authorization': f'Basic {creds}'}
)
assert r.status_code == 401

def test_basic_auth_correct_user_wrong_password_returns_401():
    client = app.test_client()
    user = 'user@host'
    wrong_passwd = 'wrong'
    creds = base64.b64encode(f'{user}:{wrong_passwd}'.encode()).decode()
    r = client.get(
        '/basic-auth/user%40host/secret',
        headers={'Authorization': f'Basic {creds}'}
    )
    assert r.status_code == 401


import base64
from httpbin.core import app

client = app.test_client()

user = 'alice'
passwd = 'secret123'
creds = base64.b64encode(f'{user}:{passwd}'.encode()).decode()

r = client.get(
    '/basic-auth/alice/secret123',
    headers={'Authorization': f'Basic {creds}'}
)
assert r.status_code == 200
data = r.get_json()
assert data['authenticated'] == True
assert data['user'] == 'alice'

def test_basic_auth_plain_ascii_no_encoding_positive():
    client = app.test_client()
    user = 'alice'
    passwd = 'secret123'
    creds = base64.b64encode(f'{user}:{passwd}'.encode()).decode()
    r = client.get(
        '/basic-auth/alice/secret123',
        headers={'Authorization': f'Basic {creds}'}
    )
    assert r.status_code == 200
    data = r.get_json()
    assert data['authenticated'] == True
    assert data['user'] == 'alice'


import base64
from httpbin.core import app

client = app.test_client()

user = 'colons'
passwd = 'pass:word'
creds = base64.b64encode(f'{user}:{passwd}'.encode()).decode()

r = client.get(
    '/basic-auth/colons/pass%3Aword',
    headers={'Authorization': f'Basic {creds}'}
)
assert r.status_code == 200
data = r.get_json()
assert data['authenticated'] == True
assert data['user'] == 'colons'

def test_basic_auth_encoded_colon_in_password_boundary():
    client = app.test_client()
    user = 'colons'
    passwd = 'pass:word'
    creds = base64.b64encode(f'{user}:{passwd}'.encode()).decode()
    r = client.get(
        '/basic-auth/colons/pass%3Aword',
        headers={'Authorization': f'Basic {creds}'}
    )
    assert r.status_code == 200
    data = r.get_json()
    assert data['authenticated'] == True
    assert data['user'] == 'colons'


import base64
from httpbin.core import app

client = app.test_client()

encoded_user_literal = 'user%40host'
passwd = 'passwd'
creds = base64.b64encode(f'{encoded_user_literal}:{passwd}'.encode()).decode()

r = client.get(
    '/basic-auth/user%40host/passwd',
    headers={'Authorization': f'Basic {creds}'}
)
assert r.status_code == 401

def test_basic_auth_encoded_user_raw_creds_mismatch_returns_401():
    client = app.test_client()
    encoded_user_literal = 'user%40host'
    passwd = 'passwd'
    creds = base64.b64encode(f'{encoded_user_literal}:{passwd}'.encode()).decode()
    r = client.get(
        '/basic-auth/user%40host/passwd',
        headers={'Authorization': f'Basic {creds}'}
    )
    assert r.status_code == 401
