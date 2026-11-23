import tempfile, os
from app import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# register a new user
resp = client.post('/auth/register', data={'username': 'u', 'password': 'p'})
assert resp.status_code in (302, 200)

# login to establish session
login_resp = client.post('/auth/login', data={'username': 'u', 'password': 'p'})
assert login_resp.status_code == 302
session_cookie = login_resp.headers.get('Set-Cookie')
assert session_cookie is not None and 'session=' in session_cookie

# logout
resp = client.get('/auth/logout')
assert resp.status_code == 302
assert resp.headers.get('Location') == '/'
cleared = resp.headers.get('Set-Cookie')
assert cleared is not None and ('session=;' in cleared or 'Expires=' in cleared)

# access protected route, should redirect to login
protected = client.get('/create')
assert protected.status_code == 302
assert protected.headers.get('Location', '').endswith('/auth/login')

import tempfile, os
from app import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.post('/auth/logout')
assert resp.status_code == 405

import tempfile, os
from app import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.get('/auth/logout')
assert resp.status_code == 302
assert resp.headers.get('Location') == '/'
cookie = resp.headers.get('Set-Cookie')
assert cookie is None or ('session=' in cookie and ('Expires=' in cookie or 'Max-Age=0' in cookie))
