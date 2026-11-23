import tempfile, os
from flaskr import create_app

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# Bootstrap DB
with app.app_context():
    from flaskr.db import init_db
    init_db()

# Register user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302

# Login
r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302

set_cookie = r.headers.get('Set-Cookie', '')
assert set_cookie != '', 'Set-Cookie header must be present after login'
assert 'HttpOnly' in set_cookie, f'HttpOnly not found in Set-Cookie: {set_cookie}'

os.unlink(path)

def test_session_cookie_has_httponly_after_login():
    fd2, path2 = tempfile.mkstemp()
    os.close(fd2)
    app2 = create_app({'TESTING': True, 'DATABASE': path2})
    client2 = app2.test_client()
    with app2.app_context():
        from flaskr.db import init_db
        init_db()
    r2 = client2.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
    assert r2.status_code == 302
    r2 = client2.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
    assert r2.status_code == 302
    sc = r2.headers.get('Set-Cookie', '')
    assert sc != ''
    assert 'HttpOnly' in sc
    os.unlink(path2)


import tempfile, os
from flaskr import create_app

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

with app.app_context():
    from flaskr.db import init_db
    init_db()

# GET index without login — no session cookie should be set
r = client.get('/')
assert r.status_code == 200

# If a Set-Cookie is present it must NOT be a session cookie
# (i.e. the 'session' cookie name must not appear without a real login)
set_cookie = r.headers.get('Set-Cookie', '')
if set_cookie:
    # A session cookie set without login would be a security defect
    # We assert the cookie value is empty/null if session key appears
    assert 'session=' not in set_cookie or set_cookie.startswith('session=;') or 'session=""' in set_cookie, \
        f'Unexpected session cookie on unauthenticated GET: {set_cookie}'

os.unlink(path)

def test_unauthenticated_response_has_no_spurious_httponly_cookie():
    fd2, path2 = tempfile.mkstemp()
    os.close(fd2)
    app2 = create_app({'TESTING': True, 'DATABASE': path2})
    client2 = app2.test_client()
    with app2.app_context():
        from flaskr.db import init_db
        init_db()
    r2 = client2.get('/')
    assert r2.status_code == 200
    sc = r2.headers.get('Set-Cookie', '')
    if sc and 'session=' in sc:
        assert sc.startswith('session=;') or 'session=""' in sc
    os.unlink(path2)


import tempfile, os
from flaskr import create_app

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

with app.app_context():
    from flaskr.db import init_db
    init_db()

client.post('/auth/register', data={'username': 'bob', 'password': 'pass123'})
r = client.post('/auth/login', data={'username': 'bob', 'password': 'pass123'})
assert r.status_code == 302

set_cookie = r.headers.get('Set-Cookie', '')
assert set_cookie != '', 'Set-Cookie must be present'

# Exact boundary: the token must be 'HttpOnly' (RFC 6265 canonical)
assert 'HttpOnly' in set_cookie, f'Expected HttpOnly in: {set_cookie}'

# Boundary ±1 on string: ensure it is not absent by checking length > 0
assert len(set_cookie) > 0

# Mutation guard: 'httponly' alone (all-lower) would be a mutation
# We verify the mixed-case form is present, not just any case variant
lower_cookie = set_cookie.lower()
assert 'httponly' in lower_cookie, 'httponly (case-insensitive) must appear'

os.unlink(path)

def test_httponly_attribute_exact_string_case_sensitive():
    fd2, path2 = tempfile.mkstemp()
    os.close(fd2)
    app2 = create_app({'TESTING': True, 'DATABASE': path2})
    client2 = app2.test_client()
    with app2.app_context():
        from flaskr.db import init_db
        init_db()
    client2.post('/auth/register', data={'username': 'bob', 'password': 'pass123'})
    r2 = client2.post('/auth/login', data={'username': 'bob', 'password': 'pass123'})
    assert r2.status_code == 302
    sc = r2.headers.get('Set-Cookie', '')
    assert sc != ''
    assert 'HttpOnly' in sc
    assert len(sc) > 0
    assert 'httponly' in sc.lower()
    os.unlink(path2)


import tempfile, os
from flaskr import create_app

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

with app.app_context():
    from flaskr.db import init_db
    init_db()

client.post('/auth/register', data={'username': 'carol', 'password': 'rightpass'})

# Wrong password — login must fail
r = client.post('/auth/login', data={'username': 'carol', 'password': 'wrongpass'})
assert r.status_code == 200, f'Expected 200 on failed login, got {r.status_code}'

# On failed login no new authenticated session cookie should be issued
set_cookie = r.headers.get('Set-Cookie', '')
# If a session cookie IS set it must not carry HttpOnly (no auth session established)
if set_cookie and 'session=' in set_cookie:
    # The session value should be empty/cleared, not a valid auth session
    assert 'HttpOnly' not in set_cookie or set_cookie.count('session=') == 0, \
        f'HttpOnly session cookie must not be set on failed login: {set_cookie}'

os.unlink(path)

def test_session_cookie_httponly_not_present_on_failed_login():
    fd2, path2 = tempfile.mkstemp()
    os.close(fd2)
    app2 = create_app({'TESTING': True, 'DATABASE': path2})
    client2 = app2.test_client()
    with app2.app_context():
        from flaskr.db import init_db
        init_db()
    client2.post('/auth/register', data={'username': 'carol', 'password': 'rightpass'})
    r2 = client2.post('/auth/login', data={'username': 'carol', 'password': 'wrongpass'})
    assert r2.status_code == 200
    sc = r2.headers.get('Set-Cookie', '')
    if sc and 'session=' in sc and 'HttpOnly' in sc:
        assert False, f'HttpOnly session cookie must not be issued on failed login: {sc}'
    os.unlink(path2)
