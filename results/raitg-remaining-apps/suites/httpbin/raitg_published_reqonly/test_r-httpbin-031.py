from httpbin.core import app

def test_set_single_cookie_positive():
    client = app.test_client()
    r = client.get('/cookies/set?foo=bar', follow_redirects=True)
    assert r.status_code == 200
    data = r.get_json()
    assert data is not None
    assert 'cookies' in data
    cookies = data['cookies']
    assert cookies.get('foo') == 'bar'
    assert len(cookies) == 1
from httpbin.core import app

def test_set_multiple_cookies_positive():
    client = app.test_client()
    r = client.get('/cookies/set?alpha=1&beta=2&gamma=3', follow_redirects=True)
    assert r.status_code == 200
    data = r.get_json()
    assert data is not None
    assert 'cookies' in data
    cookies = data['cookies']
    assert cookies.get('alpha') == '1'
    assert cookies.get('beta') == '2'
    assert cookies.get('gamma') == '3'
    assert len(cookies) == 3
from httpbin.core import app

def test_set_cookie_no_params_negative():
    client = app.test_client()
    r = client.get('/cookies/set', follow_redirects=True)
    assert r.status_code == 200
    data = r.get_json()
    assert data is not None
    assert 'cookies' in data
    cookies = data['cookies']
    assert isinstance(cookies, dict)
    assert len(cookies) == 0
from httpbin.core import app

def test_set_cookie_single_char_key_value_boundary():
    client = app.test_client()
    r = client.get('/cookies/set?a=b', follow_redirects=True)
    assert r.status_code == 200
    data = r.get_json()
    assert data is not None
    assert 'cookies' in data
    cookies = data['cookies']
    assert cookies.get('a') == 'b'
    assert len(cookies) == 1
from httpbin.core import app

def test_set_cookie_empty_value_boundary():
    client = app.test_client()
    r = client.get('/cookies/set?mykey=', follow_redirects=True)
    assert r.status_code == 200
    data = r.get_json()
    assert data is not None
    assert 'cookies' in data
    cookies = data['cookies']
    assert 'mykey' in cookies
    assert cookies['mykey'] == ''
    assert len(cookies) == 1
from httpbin.core import app

def test_set_cookie_two_pairs_decision_table():
    client = app.test_client()
    r = client.get('/cookies/set?x=hello&y=world', follow_redirects=True)
    assert r.status_code == 200
    data = r.get_json()
    assert data is not None
    assert 'cookies' in data
    cookies = data['cookies']
    assert cookies.get('x') == 'hello'
    assert cookies.get('y') == 'world'
    assert len(cookies) == 2
from httpbin.core import app

def test_set_cookie_redirect_without_follow_negative():
    client = app.test_client()
    r = client.get('/cookies/set?k=v', follow_redirects=False)
    assert r.status_code == 302
    location = r.headers.get('Location', '')
    assert '/cookies' in location
