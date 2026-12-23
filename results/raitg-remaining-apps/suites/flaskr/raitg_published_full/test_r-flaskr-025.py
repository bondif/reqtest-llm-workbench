import tempfile, os
from flaskr import create_app
from flaskr.db import get_db
import sqlite3

fd, path = tempfile.mkstemp(suffix='.sqlite'); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    app.test_cli_runner().invoke(args=['init-db'])

def test_get_db_returns_same_connection_within_request():
    with app.app_context():
        conn1 = get_db()
        conn2 = get_db()
        assert conn1 is conn2, 'get_db() must return the same object on repeated calls'
        assert isinstance(conn1, sqlite3.Connection)
        assert id(conn1) == id(conn2)


import tempfile, os
from flaskr import create_app
from flaskr.db import get_db
import sqlite3

fd, path = tempfile.mkstemp(suffix='.sqlite'); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    app.test_cli_runner().invoke(args=['init-db'])

def test_get_db_different_connections_across_requests():
    with app.app_context():
        conn_a = get_db()
        id_a = id(conn_a)
    with app.app_context():
        conn_b = get_db()
        id_b = id(conn_b)
    assert id_a != id_b, 'Separate request contexts must not share the same connection object'
    assert isinstance(conn_b, sqlite3.Connection)


import tempfile, os
from flaskr import create_app
from flaskr.db import get_db, close_db
from flask import g
import sqlite3

fd, path = tempfile.mkstemp(suffix='.sqlite'); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    app.test_cli_runner().invoke(args=['init-db'])

def test_close_db_removes_connection_from_g():
    with app.app_context():
        conn_before = get_db()
        assert 'db' in g.__dict__ or hasattr(g, 'db')
        close_db()
        assert g.get('db', None) is None, 'close_db must remove db from g'
        conn_after = get_db()
        assert isinstance(conn_after, sqlite3.Connection)
        assert conn_after is not conn_before, 'After close_db a new connection must be created'


import tempfile, os
from flaskr import create_app
from flaskr.db import get_db
from flask import g
import sqlite3

fd, path = tempfile.mkstemp(suffix='.sqlite'); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    app.test_cli_runner().invoke(args=['init-db'])

def test_g_db_absent_before_first_get_db_call():
    with app.app_context():
        before = g.get('db', None)
        assert before is None, 'g.db must not exist before get_db() is called'
        conn = get_db()
        after = g.get('db', None)
        assert after is not None, 'g.db must exist after get_db() is called'
        assert isinstance(after, sqlite3.Connection)
        assert after is conn


import tempfile, os
from flaskr import create_app
from flaskr.db import get_db
import sqlite3

fd, path = tempfile.mkstemp(suffix='.sqlite'); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    app.test_cli_runner().invoke(args=['init-db'])

def test_get_db_connection_is_reused_across_multiple_calls_same_request():
    with app.app_context():
        c1 = get_db()
        c2 = get_db()
        c3 = get_db()
        assert c1 is c2, 'Second call must return same object as first'
        assert c2 is c3, 'Third call must return same object as second'
        assert id(c1) == id(c2) == id(c3)
        assert isinstance(c1, sqlite3.Connection)


import tempfile, os, sqlite3
from unittest.mock import patch
from flaskr import create_app

fd, path = tempfile.mkstemp(suffix='.sqlite'); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    app.test_cli_runner().invoke(args=['init-db'])

def test_http_request_uses_single_db_connection_via_hello_endpoint():
    client = app.test_client()
    r = client.get('/hello')
    assert r.status_code == 200
    assert r.data == b'Hello, World!'

def test_get_db_connect_called_once_per_request():
    connect_calls = []
    real_connect = sqlite3.connect
    def counting_connect(*a, **kw):
        connect_calls.append(1)
        return real_connect(*a, **kw)
    with patch('flaskr.db.sqlite3.connect', side_effect=counting_connect):
        client = app.test_client()
        client.get('/')
    assert len(connect_calls) <= 1, f'Expected at most 1 connect call, got {len(connect_calls)}'


import tempfile, os, sqlite3
from flaskr import create_app
from flaskr.db import get_db

fd, path = tempfile.mkstemp(suffix='.sqlite'); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    app.test_cli_runner().invoke(args=['init-db'])

def test_teardown_closes_db_after_request_context_exits():
    ctx = app.app_context()
    ctx.push()
    conn = get_db()
    assert isinstance(conn, sqlite3.Connection)
    ctx.pop()
    try:
        conn.execute('SELECT 1')
        raised = False
    except Exception:
        raised = True
    assert raised, 'Connection must be closed after app context teardown'
