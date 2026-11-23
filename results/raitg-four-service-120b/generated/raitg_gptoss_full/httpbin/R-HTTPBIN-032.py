from httpbin.core import app
client = app.test_client()
# set cookie
r = client.get('/cookies/set?session=abc')
assert r.status_code == 302
assert r.headers['Location'].endswith('/cookies')
# delete cookie
r = client.get('/cookies/delete?session')
assert r.status_code == 302
assert r.headers['Location'].endswith('/cookies')
set_cookie_hdr = r.headers.get('Set-Cookie')
assert set_cookie_hdr is not None
assert 'session=' in set_cookie_hdr
assert 'Expires=Thu, 01 Jan 1970' in set_cookie_hdr
# verify cookie gone
r = client.get('/cookies')
assert r.status_code == 200
data = r.get_json()
assert 'session' not in data['cookies']

from httpbin.core import app
client = app.test_client()
# delete without specifying any cookie name
r = client.get('/cookies/delete')
assert r.status_code == 302
assert r.headers['Location'].endswith('/cookies')
assert 'Set-Cookie' not in r.headers

from httpbin.core import app
client = app.test_client()
# set two cookies
r = client.get('/cookies/set?c1=1&c2=2')
assert r.status_code == 302
# delete both cookies
r = client.get('/cookies/delete?c1&c2')
assert r.status_code == 302
hdrs = r.headers.getlist('Set-Cookie')
assert len(hdrs) == 2
names = {h.split('=')[0] for h in hdrs}
assert names == {'c1', 'c2'}
for h in hdrs:
    assert 'Expires=Thu, 01 Jan 1970' in h
# verify cookies are gone
r = client.get('/cookies')
assert r.status_code == 200
data = r.get_json()
assert 'c1' not in data['cookies']
assert 'c2' not in data['cookies']
