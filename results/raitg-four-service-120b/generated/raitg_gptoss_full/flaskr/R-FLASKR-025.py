import os, tempfile
from flaskr import create_app
from flaskr.db import get_db
from flask import g
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.test_request_context('/'):
    conn1 = get_db()
    conn2 = get_db()
    assert conn1 is conn2
    assert isinstance(conn1, type(conn2))
    assert hasattr(g, 'db')


import os, tempfile
from flaskr import create_app
from flaskr.db import get_db
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.test_request_context('/'):
    conn_first = get_db()
    first_id = id(conn_first)
with app.test_request_context('/'):
    conn_second = get_db()
    second_id = id(conn_second)
assert first_id != second_id


import os, tempfile
from flaskr import create_app
from flaskr.db import get_db
from flask import g
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.test_request_context('/'):
    _ = get_db()
    assert 'db' in g
# after exiting the context, g should be cleared of 'db'
assert 'db' not in g
