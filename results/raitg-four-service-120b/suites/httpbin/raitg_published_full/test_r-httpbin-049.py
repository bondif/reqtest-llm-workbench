import base64
from httpbin.core import app

def test_basic_auth_valid_credentials_both_segments_returns_200():
    client = app.test_client()
    creds = base64.b64encode(b'myuser:mypass').decode('utf-8')
    r = client.get('/basic-auth/myuser/mypass', headers={'Authorization': f'Basic {creds}'})
    assert r.status_code == 200
    data = r.get_json()
    assert data['authenticated'] == True
    assert data['user'] == 'myuser'
import base64
from httpbin.core import app

def test_basic_auth_missing_passwd_segment_returns_404():
    client = app.test_client()
    creds = base64.b64encode(b'myuser:').decode('utf-8')
    r = client.get('/basic-auth/myuser', headers={'Authorization': f'Basic {creds}'})
    assert r.status_code == 404
from httpbin.core import app

def test_basic_auth_missing_both_segments_returns_404():
    client = app.test_client()
    r = client.get('/basic-auth/')
    assert r.status_code == 404
import base64
from httpbin.core import app

def test_basic_auth_wrong_credentials_returns_401_with_www_authenticate():
    client = app.test_client()
    creds = base64.b64encode(b'wronguser:wrongpass').decode('utf-8')
    r = client.get('/basic-auth/myuser/mypass', headers={'Authorization': f'Basic {creds}'})
    assert r.status_code == 401
    assert 'WWW-Authenticate' in r.headers
import base64
from httpbin.core import app

def test_basic_auth_single_char_user_and_passwd_boundary():
    client = app.test_client()
    creds = base64.b64encode(b'a:b').decode('utf-8')
    r = client.get('/basic-auth/a/b', headers={'Authorization': f'Basic {creds}'})
    assert r.status_code == 200
    data = r.get_json()
    assert data['authenticated'] == True
    assert data['user'] == 'a'
import base64
from httpbin.core import app

def test_basic_auth_correct_user_wrong_passwd_returns_401():
    client = app.test_client()
    creds = base64.b64encode(b'myuser:WRONGPASS').decode('utf-8')
    r = client.get('/basic-auth/myuser/mypass', headers={'Authorization': f'Basic {creds}'})
    assert r.status_code == 401
import base64
from httpbin.core import app

def test_basic_auth_wrong_user_correct_passwd_returns_401():
    client = app.test_client()
    creds = base64.b64encode(b'WRONGUSER:mypass').decode('utf-8')
    r = client.get('/basic-auth/myuser/mypass', headers={'Authorization': f'Basic {creds}'})
    assert r.status_code == 401
from httpbin.core import app

def test_basic_auth_no_auth_header_returns_401():
    client = app.test_client()
    r = client.get('/basic-auth/myuser/mypass')
    assert r.status_code == 401
    assert 'WWW-Authenticate' in r.headers
import base64
from httpbin.core import app

def test_basic_auth_response_payload_exact_fields():
    client = app.test_client()
    creds = base64.b64encode(b'testuser:testpass').decode('utf-8')
    r = client.get('/basic-auth/testuser/testpass', headers={'Authorization': f'Basic {creds}'})
    assert r.status_code == 200
    data = r.get_json()
    assert data['authenticated'] is True
    assert data['user'] == 'testuser'
    assert 'authenticated' in data
    assert 'user' in data
