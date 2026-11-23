import tempfile, os
from flaskr import create_app, db
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
# First request: two calls should return the same object
with app.test_request_context('/'):
    conn1 = db.get_db()
    conn2 = db.get_db()
    assert conn1 is conn2
    first_id = id(conn1)
# Second request: should get a new connection object
with app.test_request_context('/'):
    conn3 = db.get_db()
    assert id(conn3) != first_id

import tempfile, os
from flaskr import create_app, db
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
raised = False
try:
    db.get_db()
except RuntimeError as e:
    raised = True
    assert "working outside of request context" in str(e)
assert raised

import tempfile, os, sqlite3
from flaskr import create_app, db
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
# Open request and use connection
with app.test_request_context('/'):
    conn = db.get_db()
    cur = conn.cursor()
    cur.execute('SELECT 1')
    assert cur.fetchone()[0] == 1
# After context exit, connection should be closed
try:
    conn.execute('SELECT 1')
except sqlite3.ProgrammingError as e:
    assert "closed" in str(e)
else:
    assert False, "connection not closed after request teardown"
