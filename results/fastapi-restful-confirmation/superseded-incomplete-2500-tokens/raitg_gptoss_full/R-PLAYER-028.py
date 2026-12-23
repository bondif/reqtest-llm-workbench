from fastapi.testclient import TestClient
from app import app, engine
from sqlalchemy import inspect, MetaData, Table

# Ensure the table does not exist before startup
inspector = inspect(engine)
if inspector.has_table("players"):
    meta = MetaData()
    players = Table("players", meta, autoload_with=engine)
    players.drop(engine)

# Trigger startup
client = TestClient(app)

# Re-inspect after startup
inspector = inspect(engine)
assert inspector.has_table("players"), "Players table should be created on startup"

from fastapi.testclient import TestClient
from app import app, engine
from sqlalchemy import exc

# Monkeypatch engine.connect to simulate connection failure
original_connect = engine.connect

def bad_connect(*args, **kwargs):
    raise exc.OperationalError("test", "test", Exception("Connection failed"))

engine.connect = bad_connect

try:
    client = TestClient(app)
    assert False, "Startup should have failed due to connection error"
except exc.OperationalError as e:
    assert "Connection failed" in str(e), "Expected connection error"
finally:
    engine.connect = original_connect

from fastapi.testclient import TestClient
from app import app, engine
from sqlalchemy import inspect, MetaData, Table

# Pre-create the players table if it does not exist
meta = MetaData()
players = Table("players", meta, autoload_with=engine)
if not inspect(engine).has_table("players"):
    players.create(engine)

# Trigger startup
client = TestClient(app)

# Verify the table still exists
assert inspect(engine).has_table("players"), "Players table should still exist after startup"
