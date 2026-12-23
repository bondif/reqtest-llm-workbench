import tempfile, os, sqlite3
from flaskr import create_app
class DummyConn:
    def __init__(self):
        self.closed = False
    def close(self):
        self.closed = True
    def cursor(self):
        return self
    def execute(self, *args, **kwargs):
        return self
    def fetchone(self):
        return None
    def fetchall(self):
        return []
connections = []
def dummy_connect(*args, **kwargs):
    conn = DummyConn()
    connections.append(conn)
    return conn
sqlite3.connect = dummy_connect
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/')
assert r.status_code == 200
assert connections[0].closed

import tempfile, os, sqlite3
from flaskr import create_app
class DummyConn:
    def __init__(self):
        self.closed = False
    def close(self):
        self.closed = True
    def cursor(self):
        return self
    def execute(self, *args, **kwargs):
        return self
    def fetchone(self):
        return None
    def fetchall(self):
        return []
connections = []
def dummy_connect(*args, **kwargs):
    conn = DummyConn()
    connections.append(conn)
    return conn
sqlite3.connect = dummy_connect
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/register', data={'password': 'a'})
assert r.status_code == 400
assert connections[0].closed

import tempfile, os, sqlite3
from flaskr import create_app
import flaskr.db as db_module
class DummyConn:
    def __init__(self):
        self.closed = False
    def close(self):
        self.closed = True
    def cursor(self):
        return self
    def execute(self, *args, **kwargs):
        return self
    def fetchone(self):
        return None
    def fetchall(self):
        return []
connections = []
def dummy_connect(*args, **kwargs):
    conn = DummyConn()
    connections.append(conn)
    return conn
sqlite3.connect = dummy_connect
original_get_db = db_module.get_db
def get_db_raise():
    conn = original_get_db()
    raise RuntimeError("Simulated DB error")
db_module.get_db = get_db_raise
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/')
assert r.status_code == 500
assert connections[0].closed
