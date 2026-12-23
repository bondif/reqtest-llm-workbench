from flaskr import app
from flaskr.db import get_db

with app.test_request_context():
    conn1 = get_db()
    conn2 = get_db()
    assert conn1 is conn2, "Connection objects differ within same request"

from flaskr import app
from flaskr.db import get_db

with app.test_request_context():
    conn1 = get_db()
    conn1.close()
    conn2 = get_db()
    assert conn1 is not conn2, "Connection reused after close, expected new connection"

from flaskr import app
from flaskr.db import get_db

with app.test_request_context():
    conn = get_db()
    for _ in range(10):
        assert get_db() is conn, "Connection changed during multiple accesses"
