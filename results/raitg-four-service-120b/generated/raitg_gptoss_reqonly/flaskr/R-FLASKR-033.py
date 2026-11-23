from flaskr import create_app, get_db
import tempfile, os

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

title = "Test Title"
body = "Test Body"
with app.app_context():
    db = get_db()
    db.execute("INSERT INTO post (title, body) VALUES (?, ?)", (title, body))
    db.commit()
    post_id = db.execute("SELECT id FROM post ORDER BY id DESC").fetchone()[0]

resp = client.get(f"/{post_id}/update")
assert resp.status_code == 200
assert title.encode() in resp.data
assert body.encode() in resp.data

os.unlink(db_path)

from flaskr import create_app
import tempfile, os

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

nonexistent_id = 9999
resp = client.get(f"/{nonexistent_id}/update")
assert resp.status_code == 404

os.unlink(db_path)

from flaskr import create_app, get_db
import tempfile, os

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

title = "T" * 1024
body = "B" * 1024
with app.app_context():
    db = get_db()
    db.execute("INSERT INTO post (title, body) VALUES (?, ?)", (title, body))
    db.commit()
    post_id = db.execute("SELECT id FROM post ORDER BY id DESC").fetchone()[0]

resp = client.get(f"/{post_id}/update")
assert resp.status_code == 200
assert title.encode() in resp.data
assert body.encode() in resp.data

os.unlink(db_path)
