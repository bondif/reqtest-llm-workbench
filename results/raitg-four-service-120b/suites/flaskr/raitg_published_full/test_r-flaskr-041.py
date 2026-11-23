import os
from flaskr import create_app

def test_default_database_config_ends_with_flaskr_sqlite():
    app = create_app()
    db_path = app.config['DATABASE']
    basename = os.path.basename(db_path)
    assert basename == 'flaskr.sqlite', f'Expected flaskr.sqlite, got {basename}'
import os, sqlite3, tempfile
from flaskr import create_app

def test_user_persisted_in_sqlite_file_after_register():
    fd, db_path = tempfile.mkstemp(suffix='.sqlite')
    os.close(fd)
    try:
        app = create_app({'TESTING': True, 'DATABASE': db_path})
        with app.app_context():
            from flaskr.db import init_db
            init_db()
        client = app.test_client()
        r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
        assert r.status_code == 302, f'Expected 302, got {r.status_code}'
        assert os.path.exists(db_path)
        conn = sqlite3.connect(db_path)
        row = conn.execute("SELECT username FROM user WHERE username='alice'").fetchone()
        conn.close()
        assert row is not None, 'User alice not found in sqlite file'
        assert row[0] == 'alice'
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)
import os, sqlite3, tempfile
from flaskr import create_app

def test_post_persisted_in_sqlite_file_after_create():
    fd, db_path = tempfile.mkstemp(suffix='.sqlite')
    os.close(fd)
    try:
        app = create_app({'TESTING': True, 'DATABASE': db_path})
        with app.app_context():
            from flaskr.db import init_db
            init_db()
        client = app.test_client()
        client.post('/auth/register', data={'username': 'bob', 'password': 'pass'})
        client.post('/auth/login', data={'username': 'bob', 'password': 'pass'})
        r = client.post('/create', data={'title': 'Hello', 'body': 'World'})
        assert r.status_code == 302, f'Expected 302, got {r.status_code}'
        conn = sqlite3.connect(db_path)
        rows = conn.execute("SELECT title, body FROM post WHERE title='Hello'").fetchall()
        conn.close()
        assert len(rows) == 1, f'Expected 1 post, got {len(rows)}'
        assert rows[0][0] == 'Hello'
        assert rows[0][1] == 'World'
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)
import os, tempfile
from flaskr import create_app

def test_custom_database_path_overrides_default():
    fd, custom_path = tempfile.mkstemp(suffix='_custom.db')
    os.close(fd)
    try:
        app = create_app({'TESTING': True, 'DATABASE': custom_path})
        assert app.config['DATABASE'] == custom_path, f"Expected {custom_path}, got {app.config['DATABASE']}"
        assert not app.config['DATABASE'].endswith('flaskr.sqlite'), 'Custom path should not end with flaskr.sqlite'
        assert os.path.basename(app.config['DATABASE']) != 'flaskr.sqlite'
    finally:
        if os.path.exists(custom_path):
            os.unlink(custom_path)
import os, tempfile
from flaskr import create_app

def test_sqlite_file_magic_bytes_confirm_sqlite3_format():
    fd, db_path = tempfile.mkstemp(suffix='.sqlite')
    os.close(fd)
    try:
        app = create_app({'TESTING': True, 'DATABASE': db_path})
        with app.app_context():
            from flaskr.db import init_db
            init_db()
        assert os.path.exists(db_path)
        file_size = os.path.getsize(db_path)
        assert file_size > 0, f'Database file is empty, size={file_size}'
        with open(db_path, 'rb') as f:
            magic = f.read(16)
        expected_magic = b'SQLite format 3\x00'
        assert magic == expected_magic, f'Expected sqlite3 magic header, got {magic!r}'
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)
import os, sqlite3, tempfile
from flaskr import create_app

def test_register_duplicate_user_returns_error_not_persisted_twice():
    fd, db_path = tempfile.mkstemp(suffix='.sqlite')
    os.close(fd)
    try:
        app = create_app({'TESTING': True, 'DATABASE': db_path})
        with app.app_context():
            from flaskr.db import init_db
            init_db()
        client = app.test_client()
        r1 = client.post('/auth/register', data={'username': 'carol', 'password': 'pw'})
        assert r1.status_code == 302, f'First register expected 302, got {r1.status_code}'
        r2 = client.post('/auth/register', data={'username': 'carol', 'password': 'pw'})
        assert r2.status_code == 200, f'Duplicate register expected 200, got {r2.status_code}'
        assert b'already registered' in r2.data, 'Expected already registered error'
        conn = sqlite3.connect(db_path)
        count = conn.execute("SELECT COUNT(*) FROM user WHERE username='carol'").fetchone()[0]
        conn.close()
        assert count == 1, f'Expected exactly 1 carol row, got {count}'
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)
import os
from flaskr import create_app

def test_database_path_contains_flaskr_sqlite_as_exact_filename():
    app = create_app()
    db_path = app.config['DATABASE']
    basename = os.path.basename(db_path)
    assert basename == 'flaskr.sqlite', f'Got {basename!r}, expected exactly "flaskr.sqlite"'
    assert basename != 'flaskr.db'
    assert basename != 'flaskr.sqlite3'
    assert basename != 'flask.sqlite'
    assert basename != 'flaskr_sqlite'
    assert '.' in basename
    stem, ext = basename.rsplit('.', 1)
    assert stem == 'flaskr', f'Stem should be flaskr, got {stem!r}'
    assert ext == 'sqlite', f'Extension should be sqlite, got {ext!r}'
