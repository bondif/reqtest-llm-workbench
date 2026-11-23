import os
from fastapi.testclient import TestClient
from main import app, engine
client = TestClient(app)
resp = client.get("/lifecycle")
assert resp.status_code == 200
assert resp.json().get("schema_created") is True
with engine.connect() as conn:
    rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='players'").fetchall()
    assert len(rows) == 1
    assert rows[0][0] == "players"

import os
from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.post("/lifecycle")
assert resp.status_code == 405
assert "Method Not Allowed" in resp.text

import os, tempfile, sqlite3
from fastapi.testclient import TestClient
# create temp DB with correct players table
fd, path = tempfile.mkstemp(suffix=".db")
os.close(fd)
conn = sqlite3.connect(path)
conn.execute("CREATE TABLE players (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
conn.commit()
conn.close()
os.environ["DATABASE_URL"] = f"sqlite:///{path}"
from main import app, engine
client = TestClient(app)
resp = client.get("/lifecycle")
assert resp.status_code == 200
assert resp.json().get("schema_created") is True
with engine.connect() as c:
    rows = c.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name='players'").fetchone()
    assert rows[0] == 1
