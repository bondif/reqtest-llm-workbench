from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# Action: Send GET request to /players/squadNumber/10
r = client.get("/players/squadNumber/10")
# Expected: HTTP status code 200
assert r.status_code == 200

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# Action: Send GET request to /players/squadNumber/abc
r = client.get("/players/squadNumber/abc")
# Expected: HTTP status code 422
assert r.status_code == 422

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# Action: Send GET request to /players/squadNumber/1
r = client.get("/players/squadNumber/1")
# Expected: HTTP status code 200
assert r.status_code == 200
