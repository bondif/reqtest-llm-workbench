from flaskr import create_app
from flaskr.db import get_db
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.test_request_context('/hello'):
    db1 = get_db()
    db2 = get_db()
    assert db1 is db2

from flaskr import create_app
from flaskr.db import get_db
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.test_request_context('/hello'):
    db1 = get_db()
with app.test_request_context('/hello'):
    db2 = get_db()
assert db1 is not db2

from flaskr import create_app
from flaskr.db import get_db, close_db
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.test_request_context('/hello'):
    db1 = get_db()
    close_db()
    db2 = get_db()
    assert db1 is not db2
