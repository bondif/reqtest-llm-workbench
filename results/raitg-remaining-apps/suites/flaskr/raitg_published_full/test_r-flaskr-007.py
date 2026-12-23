import tempfile, os
from flaskr import create_app

def test_get_login_returns_200_with_form_elements():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    client = app.test_client()
    r = client.get('/auth/login')
    assert r.status_code == 200
    assert b'<form' in r.data
    assert b'name="username"' in r.data
    assert b'name="password"' in r.data
    assert b'/auth/login' in r.data
    os.unlink(path)
import tempfile, os
from flaskr import create_app

def test_wrong_path_near_login_returns_404():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    client = app.test_client()
    r_short = client.get('/auth/logi')
    assert r_short.status_code == 404
    r_long = client.get('/auth/loginx')
    assert r_long.status_code == 404
    r_exact = client.get('/auth/login')
    assert r_exact.status_code == 200
    os.unlink(path)
import tempfile, os
from flaskr import create_app

def test_post_to_login_without_credentials_not_same_as_get():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    client = app.test_client()
    r_post = client.post('/auth/login', data={'username': 'nouser', 'password': 'nopass'})
    assert r_post.status_code == 200
    assert b'Incorrect username.' in r_post.data
    r_get = client.get('/auth/login')
    assert r_get.status_code == 200
    assert b'Incorrect username.' not in r_get.data
    assert b'name="username"' in r_get.data
    os.unlink(path)
import tempfile, os
from flaskr import create_app

def test_get_login_content_type_is_html():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    client = app.test_client()
    r = client.get('/auth/login')
    assert r.status_code == 200
    content_type = r.headers.get('Content-Type', '')
    assert 'text/html' in content_type
    assert len(r.data) > 0
    os.unlink(path)
import tempfile, os
from flaskr import create_app

def test_get_login_unauthenticated_session_still_serves_form():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    with app.test_client() as client:
        r = client.get('/auth/login')
        assert r.status_code == 200
        assert r.status_code != 302
        assert b'<form' in r.data
        assert b'name="username"' in r.data
        assert b'name="password"' in r.data
    os.unlink(path)
