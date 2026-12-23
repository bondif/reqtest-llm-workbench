from fastapi.testclient import TestClient
from app import app, engine
import sqlalchemy

client = TestClient(app)

# Ensure the players table does not exist before test
with engine.connect() as conn:
    conn.execute(sqlalchemy.text("DROP TABLE IF EXISTS players"))

# Trigger startup via lifecycle endpoint
response = client.get("/lifecycle")
assert response.status_code == 200, f"Expected 200, got {response.status_code}"

# Verify table creation
with engine.connect() as conn:
    result = conn.execute(sqlalchemy.text("SELECT name FROM sqlite_master WHERE type='table' AND name='players'")).fetchone()
    assert result is not None, "Players table was not created on startup"


from fastapi.testclient import TestClient
from app import app, engine, DATABASE_URL
import os
import urllib.parse

client = TestClient(app)

# Parse SQLite file path from DATABASE_URL
parsed = urllib.parse.urlparse(DATABASE_URL)
if parsed.scheme != "sqlite":
    raise RuntimeError("Test assumes SQLite database")

db_path = parsed.path.lstrip("/")

# Remove database file if it exists
if os.path.exists(db_path):
    os.remove(db_path)

# Trigger startup via lifecycle endpoint
response = client.get("/lifecycle")
assert response.status_code >= 500, f"Expected 5xx, got {response.status_code}"

# Clean up: recreate database file for subsequent tests
with open(db_path, "w") as f:
    f.write("")


from fastapi.testclient import TestClient
from app import app, engine, DATABASE_URL
import os
import urllib.parse
import sqlalchemy

client = TestClient(app)

# Parse SQLite file path from DATABASE_URL
parsed = urllib.parse.urlparse(DATABASE_URL)
if parsed.scheme != "sqlite":
    raise RuntimeError("Test assumes SQLite database")

db_path = parsed.path.lstrip("/")

# Ensure database file exists and is empty
with open(db_path, "w") as f:
    f.write("")

# Trigger startup via lifecycle endpoint
response = client.get("/lifecycle")
assert response.status_code == 200, f"Expected 200, got {response.status_code}"

# Verify table creation
with engine.connect() as conn:
    result = conn.execute(sqlalchemy.text("SELECT name FROM sqlite_master WHERE type='table' AND name='players'")).fetchone()
    assert result is not None, "Players table was not created on startup with empty database"
