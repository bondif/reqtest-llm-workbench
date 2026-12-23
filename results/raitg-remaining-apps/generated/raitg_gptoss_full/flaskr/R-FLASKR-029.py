from flaskr import create_app
from flaskr.db import init_db, get_db
from flaskr.auth import load_logged_in_user
import tempfile, os
from flask import session, g

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    init_db()
    db = get_db()
    db.execute("INSERT INTO user (username, password) VALUES (?,?)", ("testuser", "hashed"))
    db.commit()
    user_id = db.execute("SELECT id FROM user WHERE username = ?", ("testuser",)).fetchone()["id"]
with app.test_request_context('/'):
    session['user_id'] = user_id
    load_logged_in_user()
    assert g.user is not None
    assert g.user['id'] == user_id

from flaskr import create_app
from flaskr.db import init_db, get_db
from flaskr.auth import load_logged_in_user
import tempfile, os
from flask import session, g

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    init_db()
    db = get_db()
    db.execute("INSERT INTO user (username, password) VALUES (?,?)", ("testuser", "hashed"))
    db.commit()
    user_id = db.execute("SELECT id FROM user WHERE username = ?", ("testuser",)).fetchone()["id"]
with app.test_request_context('/'):
    session['user_id'] = 9999  # non-existent
    load_logged_in_user()
    assert g.user is None

from flaskr import create_app
from flaskr.db import init_db, get_db
from flaskr.auth import load_logged_in_user
import tempfile, os
from flask import session, g

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    init_db()
    db = get_db()
    db.execute("INSERT INTO user (username, password) VALUES (?,?)", ("testuser", "hashed"))
    db.commit()
    user_id = db.execute("SELECT id FROM user WHERE username = ?", ("testuser",)).fetchone()["id"]
with app.test_request_context('/'):
    # No session['user_id'] set
    load_logged_in_user()
    assert g.user is None
