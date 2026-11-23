from httpbin.core import app
client = app.test_client()
# set a cookie named foo
r_set = client.get('/cookies/set?foo=bar')
assert r_set.status_code == 302
# delete the cookie via query string
r_del = client.get('/cookies/delete?foo')
assert r_del.status_code == 302
assert r_del.headers.get('Location') == '/cookies'
sc = r_del.headers.get('Set-Cookie')
assert sc is not None
assert 'foo=' in sc
assert 'Expires=' in sc
assert 'Thu, 01 Jan 1970' in sc

from httpbin.core import app
client = app.test_client()
r = client.get('/cookies/delete')
assert r.status_code == 400

from httpbin.core import app
client = app.test_client()
name = 'a'*255
# set cookie with max‑length name
r_set = client.get(f'/cookies/set?{name}=val')
assert r_set.status_code == 302
# delete it
r_del = client.get(f'/cookies/delete?{name}')
assert r_del.status_code == 302
assert r_del.headers.get('Location') == '/cookies'
sc = r_del.headers.get('Set-Cookie')
assert sc is not None
assert f'{name}=' in sc
assert 'Expires=' in sc
assert 'Thu, 01 Jan 1970' in sc
