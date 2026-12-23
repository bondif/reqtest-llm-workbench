from httpbin.core import app
client = app.test_client()
r = client.get('/cookies/set?a=1&b=2')
assert r.status_code == 200
headers = r.headers.getlist('Set-Cookie')
assert len(headers) == 2
import http.cookies
cookies = {}
for h in headers:
    c = http.cookies.SimpleCookie(h)
    for key in c:
        cookies[key] = c[key].value
assert cookies == {'a': '1', 'b': '2'}
data = r.get_json()
assert data == {'cookies': {'a': '1', 'b': '2'}}

from httpbin.core import app
client = app.test_client()
r = client.post('/cookies/set?a=1&b=2')
assert r.status_code == 405
allow = r.headers.get('Allow')
assert allow is not None
assert 'GET' in allow

from httpbin.core import app
client = app.test_client()
r = client.get('/cookies/set?a=1')
assert r.status_code == 200
headers = r.headers.getlist('Set-Cookie')
assert len(headers) == 1
import http.cookies
c = http.cookies.SimpleCookie(headers[0])
assert c['a'].value == '1'
data = r.get_json()
assert data == {'cookies': {'a': '1'}}
