from httpbin.core import app
client = app.test_client()
# set a cookie
client.set_cookie('localhost', 'testcookie', 'value')
# delete the cookie via query string
r = client.get('/cookies/delete?testcookie=value')
assert r.status_code == 302
assert r.headers['Location'] == '/cookies'
# Set-Cookie header should be present and contain the cookie name
assert 'Set-Cookie' in r.headers
assert 'testcookie' in r.headers['Set-Cookie']
# After redirect, cookie should be gone
r2 = client.get('/cookies')
data = r2.get_json()
assert 'testcookie' not in data['cookies']

from httpbin.core import app
client = app.test_client()
# set a cookie that should remain
client.set_cookie('localhost', 'persist', 'yes')
# attempt to delete with no query string
r = client.get('/cookies/delete')
assert r.status_code == 302
assert r.headers['Location'] == '/cookies'
# No Set-Cookie header should be present
assert 'Set-Cookie' not in r.headers
# Cookie should still exist
r2 = client.get('/cookies')
data = r2.get_json()
assert 'persist' in data['cookies']

from httpbin.core import app
client = app.test_client()
# set two cookies
client.set_cookie('localhost', 'a', 'foo')
client.set_cookie('localhost', 'b', 'bar')
# delete both via query string
r = client.get('/cookies/delete?a=1&b=2')
assert r.status_code == 302
assert r.headers['Location'] == '/cookies'
# There should be two Set-Cookie headers
set_cookies = r.headers.getlist('Set-Cookie')
assert len(set_cookies) == 2
assert any('a' in sc for sc in set_cookies)
assert any('b' in sc for sc in set_cookies)
# After redirect, cookies should be gone
r2 = client.get('/cookies')
data = r2.get_json()
assert 'a' not in data['cookies']
assert 'b' not in data['cookies']
