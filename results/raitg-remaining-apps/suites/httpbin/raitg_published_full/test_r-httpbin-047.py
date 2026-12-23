from httpbin.core import app

def test_cookies_set_two_params_emits_two_set_cookie_headers():
    client = app.test_client()
    r = client.get('/cookies/set?a=1&b=2', follow_redirects=False)
    assert r.status_code == 302
    set_cookie_headers = r.headers.getlist('Set-Cookie')
    assert len(set_cookie_headers) == 2
    names_values = {}
    for h in set_cookie_headers:
        part = h.split(';')[0].strip()
        k, v = part.split('=', 1)
        names_values[k] = v
    assert names_values.get('a') == '1'
    assert names_values.get('b') == '2'
from httpbin.core import app

def test_cookies_set_no_params_emits_zero_set_cookie_headers():
    client = app.test_client()
    r = client.get('/cookies/set', follow_redirects=False)
    assert r.status_code == 302
    set_cookie_headers = r.headers.getlist('Set-Cookie')
    assert len(set_cookie_headers) == 0
    location = r.headers.get('Location')
    assert location is not None
    assert '/cookies' in location
from httpbin.core import app

def test_cookies_set_one_param_emits_exactly_one_set_cookie_header():
    client = app.test_client()
    r = client.get('/cookies/set?x=42', follow_redirects=False)
    assert r.status_code == 302
    set_cookie_headers = r.headers.getlist('Set-Cookie')
    assert len(set_cookie_headers) == 1
    part = set_cookie_headers[0].split(';')[0].strip()
    k, v = part.split('=', 1)
    assert k == 'x'
    assert v == '42'
from httpbin.core import app

def test_cookies_set_three_params_emits_exactly_three_set_cookie_headers():
    client = app.test_client()
    r = client.get('/cookies/set?p=10&q=20&r=30', follow_redirects=False)
    assert r.status_code == 302
    set_cookie_headers = r.headers.getlist('Set-Cookie')
    assert len(set_cookie_headers) == 3
    names_values = {}
    for h in set_cookie_headers:
        part = h.split(';')[0].strip()
        k, v = part.split('=', 1)
        names_values[k] = v
    assert names_values.get('p') == '10'
    assert names_values.get('q') == '20'
    assert names_values.get('r') == '30'
from httpbin.core import app
import json

def test_cookies_set_redirect_followed_returns_cookies_in_body():
    client = app.test_client()
    r = client.get('/cookies/set?a=1&b=2', follow_redirects=True)
    assert r.status_code == 200
    body = json.loads(r.data.decode('utf-8'))
    assert 'cookies' in body
    cookies = body['cookies']
    assert cookies.get('a') == '1'
    assert cookies.get('b') == '2'
    assert len(cookies) == 2
from httpbin.core import app

def test_cookies_set_cookie_name_and_value_exact_match():
    client = app.test_client()
    r = client.get('/cookies/set?foo=bar&baz=qux', follow_redirects=False)
    assert r.status_code == 302
    set_cookie_headers = r.headers.getlist('Set-Cookie')
    assert len(set_cookie_headers) == 2
    names_values = {}
    for h in set_cookie_headers:
        part = h.split(';')[0].strip()
        k, v = part.split('=', 1)
        names_values[k] = v
    assert names_values.get('foo') == 'bar'
    assert names_values.get('foo') != 'qux'
    assert names_values.get('baz') == 'qux'
    assert names_values.get('baz') != 'bar'
