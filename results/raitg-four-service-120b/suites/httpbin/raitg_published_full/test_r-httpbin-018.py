import base64
from httpbin.core import app

def test_basic_auth_correct_credentials_returns_200():
    client = app.test_client()
    creds = base64.b64encode(b'alice:secret').decode('utf-8')
    r = client.get('/basic-auth/alice/secret', headers={'Authorization': f'Basic {creds}'})
    assert r.status_code == 200
    data = r.get_json()
    assert data['authenticated'] == True
    assert data['user'] == 'alice'
    assert len(data) == 2
import base64
from httpbin.core import app

def test_basic_auth_wrong_password_returns_401():
    client = app.test_client()
    creds = base64.b64encode(b'alice:wrongpass').decode('utf-8')
    r = client.get('/basic-auth/alice/secret', headers={'Authorization': f'Basic {creds}'})
    assert r.status_code == 401
    assert r.status_code != 200
    body = r.data
    assert b'"authenticated": true' not in body
    assert b'"authenticated":true' not in body
from httpbin.core import app

def test_basic_auth_no_credentials_returns_401():
    client = app.test_client()
    r = client.get('/basic-auth/alice/secret')
    assert r.status_code == 401
    assert r.status_code != 200
    assert r.status_code != 403
    assert 'WWW-Authenticate' in r.headers
import base64
from httpbin.core import app

def test_basic_auth_wrong_username_returns_401():
    client = app.test_client()
    creds = base64.b64encode(b'bob:secret').decode('utf-8')
    r = client.get('/basic-auth/alice/secret', headers={'Authorization': f'Basic {creds}'})
    assert r.status_code == 401
    assert r.status_code != 200
    body = r.data
    assert b'"authenticated": true' not in body
    assert b'"authenticated":true' not in body
import base64
from httpbin.core import app

def test_basic_auth_single_char_credentials_boundary():
    client = app.test_client()
    creds = base64.b64encode(b'a:b').decode('utf-8')
    r = client.get('/basic-auth/a/b', headers={'Authorization': f'Basic {creds}'})
    assert r.status_code == 200
    data = r.get_json()
    assert data['authenticated'] == True
    assert data['user'] == 'a'
    assert data['user'] != 'b'
    assert len(data) == 2
import base64
from httpbin.core import app

def test_basic_auth_response_body_exact_fields():
    client = app.test_client()
    creds = base64.b64encode(b'testuser:testpass').decode('utf-8')
    r = client.get('/basic-auth/testuser/testpass', headers={'Authorization': f'Basic {creds}'})
    assert r.status_code == 200
    data = r.get_json()
    assert set(data.keys()) == {'authenticated', 'user'}
    assert data['authenticated'] is True
    assert data['authenticated'] != False
    assert data['user'] == 'testuser'
    assert data['user'] != 'testpass'
import base64
from httpbin.core import app

def test_basic_auth_user_reflected_in_response():
    client = app.test_client()
    creds = base64.b64encode(b'myuser:mypass').decode('utf-8')
    r = client.get('/basic-auth/myuser/mypass', headers={'Authorization': f'Basic {creds}'})
    assert r.status_code == 200
    data = r.get_json()
    assert data['user'] == 'myuser'
    assert data['user'] != 'mypass'
    assert data['authenticated'] == True
    assert data['authenticated'] is not False
import base64
from httpbin.core import app

def test_basic_auth_correct_user_wrong_pass_boundary():
    client = app.test_client()
    creds_bad = base64.b64encode(b'user:passwX').decode('utf-8')
    r_bad = client.get('/basic-auth/user/passwd', headers={'Authorization': f'Basic {creds_bad}'})
    assert r_bad.status_code == 401
    assert r_bad.status_code != 200
    creds_good = base64.b64encode(b'user:passwd').decode('utf-8')
    r_good = client.get('/basic-auth/user/passwd', headers={'Authorization': f'Basic {creds_good}'})
    assert r_good.status_code == 200
    data = r_good.get_json()
    assert data['authenticated'] == True
    assert data['user'] == 'user'
