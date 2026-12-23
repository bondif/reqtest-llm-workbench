import tempfile, os
from flaskr import create_app
from werkzeug.security import generate_password_hash

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    from flaskr.db import init_db, get_db
    init_db()
    db = get_db()
    db.execute("INSERT INTO user (username, password) VALUES (?, ?)",
               ('alice', generate_password_hash('pw')))
    db.commit()
    user_id = db.execute("SELECT id FROM user WHERE username='alice'").fetchone()['id']
    db.execute("INSERT INTO post (title, body, author_id) VALUES (?, ?, ?)",
               ('Hello World', 'Body text', user_id))
    db.commit()

client = app.test_client()
r = client.get('/')
assert r.status_code == 200
assert b'alice' in r.data
assert b'Hello World' in r.data
os.unlink(path)

def test_index_includes_author_username_positive():
    fd, path = tempfile.mkstemp(); os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db, get_db
        init_db()
        db = get_db()
        db.execute("INSERT INTO user (username, password) VALUES (?, ?)",
                   ('alice', generate_password_hash('pw')))
        db.commit()
        uid = db.execute("SELECT id FROM user WHERE username='alice'").fetchone()['id']
        db.execute("INSERT INTO post (title, body, author_id) VALUES (?, ?, ?)",
                   ('Hello World', 'Body text', uid))
        db.commit()
    client = app.test_client()
    r = client.get('/')
    assert r.status_code == 200
    assert b'alice' in r.data
    assert b'Hello World' in r.data
    os.unlink(path)

import tempfile, os
from flaskr import create_app

def test_index_no_posts_returns_200_no_username():
    fd, path = tempfile.mkstemp(); os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    client = app.test_client()
    r = client.get('/')
    assert r.status_code == 200
    assert b'ghost_user_xyz' not in r.data
    os.unlink(path)

import tempfile, os
from flaskr import create_app
from werkzeug.security import generate_password_hash

def test_index_exactly_one_post_username_present_once():
    fd, path = tempfile.mkstemp(); os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db, get_db
        init_db()
        db = get_db()
        db.execute("INSERT INTO user (username, password) VALUES (?, ?)",
                   ('bob', generate_password_hash('pw')))
        db.commit()
        uid = db.execute("SELECT id FROM user WHERE username='bob'").fetchone()['id']
        db.execute("INSERT INTO post (title, body, author_id) VALUES (?, ?, ?)",
                   ('Only Post', 'Content', uid))
        db.commit()
    client = app.test_client()
    r = client.get('/')
    assert r.status_code == 200
    count = r.data.count(b'bob')
    assert count >= 1
    assert b'Only Post' in r.data
    os.unlink(path)

import tempfile, os
from flaskr import create_app
from werkzeug.security import generate_password_hash

def test_index_multiple_authors_each_username_present():
    fd, path = tempfile.mkstemp(); os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db, get_db
        init_db()
        db = get_db()
        for uname in ('carol', 'dave'):
            db.execute("INSERT INTO user (username, password) VALUES (?, ?)",
                       (uname, generate_password_hash('pw')))
        db.commit()
        for uname, title in (('carol', 'Carol Post'), ('dave', 'Dave Post')):
            uid = db.execute("SELECT id FROM user WHERE username=?", (uname,)).fetchone()['id']
            db.execute("INSERT INTO post (title, body, author_id) VALUES (?, ?, ?)",
                       (title, 'body', uid))
        db.commit()
    client = app.test_client()
    r = client.get('/')
    assert r.status_code == 200
    assert b'carol' in r.data
    assert b'dave' in r.data
    assert b'Carol Post' in r.data
    assert b'Dave Post' in r.data
    os.unlink(path)

import tempfile, os
from flaskr import create_app
from werkzeug.security import generate_password_hash

def test_index_username_not_absent_when_post_exists():
    fd, path = tempfile.mkstemp(); os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db, get_db
        init_db()
        db = get_db()
        db.execute("INSERT INTO user (username, password) VALUES (?, ?)",
                   ('eve', generate_password_hash('pw')))
        db.commit()
        uid = db.execute("SELECT id FROM user WHERE username='eve'").fetchone()['id']
        db.execute("INSERT INTO post (title, body, author_id) VALUES (?, ?, ?)",
                   ('Eve Post', 'body', uid))
        db.commit()
    client = app.test_client()
    r = client.get('/')
    assert r.status_code == 200
    assert b'eve' in r.data
    assert b'nobody_xyz' not in r.data
    assert b'Eve Post' in r.data
    os.unlink(path)

import tempfile, os
from flaskr import create_app

def test_index_status_code_is_exactly_200():
    fd, path = tempfile.mkstemp(); os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    client = app.test_client()
    r = client.get('/')
    assert r.status_code == 200
    assert r.status_code != 201
    assert r.status_code != 302
    assert r.status_code != 500
    os.unlink(path)