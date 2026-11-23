import os, tempfile, sqlite3
from flaskr import create_app
import flaskr.db as db_mod

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

captured = {}
orig_get_db = db_mod.get_db

def wrapper():
    conn = orig_get_db()
    captured['conn'] = conn
    return conn

db_mod.get_db = wrapper

resp = client.get('/')
assert resp.status_code == 200

conn = captured.get('conn')
assert isinstance(conn, sqlite3.Connection)
try:
    conn.execute('SELECT 1')
    closed = False
except Exception as e:
    closed = 'closed' in str(e).lower()
assert closed is True

db_mod.get_db = orig_get_db


import os, tempfile, sqlite3
from flaskr import create_app
import flaskr.db as db_mod

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

captured = {}
orig_get_db = db_mod.get_db

def wrapper():
    conn = orig_get_db()
    captured['conn'] = conn
    return conn

db_mod.get_db = wrapper

@app.route('/error')
def error_route():
    db_mod.get_db().execute('SELECT 1')
    1/0  # trigger ZeroDivisionError

resp = client.get('/error')
assert resp.status_code == 500

conn = captured.get('conn')
assert isinstance(conn, sqlite3.Connection)
try:
    conn.execute('SELECT 1')
    closed = False
except Exception as e:
    closed = 'closed' in str(e).lower()
assert closed is True

db_mod.get_db = orig_get_db


import os, tempfile, sqlite3
from flaskr import create_app
import flaskr.db as db_mod

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

connections = []
orig_get_db = db_mod.get_db

def wrapper():
    conn = orig_get_db()
    connections.append(conn)
    return conn

db_mod.get_db = wrapper

# first request
resp1 = client.get('/')
assert resp1.status_code == 200
# second request
resp2 = client.get('/')
assert resp2.status_code == 200

assert len(connections) == 2
conn1, conn2 = connections
assert conn1 is not conn2
for conn in (conn1, conn2):
    try:
        conn.execute('SELECT 1')
        closed = False
    except Exception as e:
        closed = 'closed' in str(e).lower()
    assert closed is True

db_mod.get_db = orig_get_db
