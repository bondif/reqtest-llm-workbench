import tempfile, os
from flaskr import create_app
from flaskr.db import get_db
fd, path = tempfile.mkstemp(suffix='.sqlite')
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    from flaskr.db import init_db
    init_db()

def test_get_db_same_connection_within_request():
    with app.test_request_context('/'):
        from flask import g
        conn1 = get_db()
        conn2 = get_db()
        assert conn1 is conn2, 'get_db() must return the same connection object within one request'
        assert id(conn1) == id(conn2)
        assert hasattr(g, 'db'), "connection must be stored on flask.g as 'db'"
        assert g.db is conn1
os.unlink(path)
import tempfile, os, sqlite3
from flaskr import create_app
from flaskr.db import get_db
fd, path = tempfile.mkstemp(suffix='.sqlite')
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    from flaskr.db import init_db
    init_db()

def test_db_connection_closed_after_request_teardown():
    ctx = app.test_request_context('/')
    ctx.push()
    conn = get_db()
    assert conn is not None
    ctx.pop()
    raised = False
    try:
        conn.execute('SELECT 1')
    except Exception:
        raised = True
    assert raised, 'Closed connection must raise an exception on execute after request teardown'
os.unlink(path)
import tempfile, os
from flaskr import create_app
from flaskr.db import get_db
fd, path = tempfile.mkstemp(suffix='.sqlite')
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    from flaskr.db import init_db
    init_db()

def test_separate_requests_get_distinct_connections():
    ctx1 = app.test_request_context('/')
    ctx1.push()
    conn1 = get_db()
    conn1_id = id(conn1)
    ctx1.pop()
    ctx2 = app.test_request_context('/')
    ctx2.push()
    conn2 = get_db()
    conn2_id = id(conn2)
    ctx2.pop()
    assert conn1_id != conn2_id, 'Two separate requests must not share the same connection object'
    assert conn1 is not conn2
os.unlink(path)
import tempfile, os, sqlite3
from flaskr import create_app
from flaskr.db import get_db
fd, path = tempfile.mkstemp(suffix='.sqlite')
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    from flaskr.db import init_db
    init_db()

def test_get_db_returns_sqlite3_connection():
    with app.test_request_context('/'):
        conn = get_db()
        assert isinstance(conn, sqlite3.Connection), f'Expected sqlite3.Connection, got {type(conn)}'
        assert conn.row_factory == sqlite3.Row, 'row_factory must be sqlite3.Row per flaskr convention'
        result = conn.execute('SELECT 1 AS val').fetchone()
        assert result['val'] == 1
os.unlink(path)
import tempfile, os
from flaskr import create_app
from flaskr.db import get_db
from flask import g
fd, path = tempfile.mkstemp(suffix='.sqlite')
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    from flaskr.db import init_db
    init_db()

def test_g_db_set_on_first_call_reused_on_second():
    with app.test_request_context('/'):
        assert not hasattr(g, 'db'), 'g.db must not exist before first get_db() call'
        conn_first = get_db()
        assert hasattr(g, 'db'), 'g.db must be set after first get_db() call'
        assert g.db is conn_first
        conn_second = get_db()
        assert g.db is conn_first, 'g.db must not be replaced on second get_db() call'
        assert conn_second is conn_first
        assert id(conn_second) == id(conn_first)
os.unlink(path)
