import tempfile, os
from flaskr import create_app

def test_register_get_returns_200():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.test_client() as client:
        r = client.get('/auth/register')
        assert r.status_code == 200
        assert b'register' in r.data.lower() or b'Register' in r.data
        assert 'Location' not in r.headers
import tempfile, os
from flaskr import create_app

def test_register_get_response_contains_form_fields():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.test_client() as client:
        r = client.get('/auth/register')
        assert r.status_code == 200
        assert b'name="username"' in r.data
        assert b'name="password"' in r.data
        assert b'<form' in r.data
import tempfile, os
from flaskr import create_app

def test_register_delete_method_not_allowed():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.test_client() as client:
        r = client.delete('/auth/register')
        assert r.status_code == 405
        assert r.status_code != 200
        assert r.status_code != 302
import tempfile, os
from flaskr import create_app

def test_register_get_status_not_redirect():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.test_client() as client:
        r = client.get('/auth/register')
        assert r.status_code == 200
        assert r.status_code != 301
        assert r.status_code != 302
        assert r.status_code != 400
        assert r.status_code != 500
import tempfile, os
from flaskr import create_app

def test_register_get_content_type_html():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.test_client() as client:
        r = client.get('/auth/register')
        assert r.status_code == 200
        assert 'text/html' in r.content_type
import tempfile, os
from flaskr import create_app

def test_register_get_nonexistent_path_returns_404():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.test_client() as client:
        r = client.get('/auth/register_typo')
        assert r.status_code == 404
        assert r.status_code != 200
import tempfile, os
from flaskr import create_app

def test_register_get_response_body_nonempty_boundary():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.test_client() as client:
        r = client.get('/auth/register')
        assert r.status_code == 200
        assert len(r.data) > 0
        assert len(r.data) >= 10
