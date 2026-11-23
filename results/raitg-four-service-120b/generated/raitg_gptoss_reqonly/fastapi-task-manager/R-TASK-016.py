from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
resp = client.post('/tasks/', json={"title": "Sample task"})
assert resp.status_code == 201
payload = resp.json()
assert set(payload.keys()) == {"id", "title", "completed"}
assert payload["title"] == "Sample task"
assert payload["completed"] is False

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
resp = client.post('/tasks/', json={"title": "Bad task", "completed": "yes"})
assert resp.status_code == 422
assert "value is not a valid boolean" in resp.text

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# Omitted completed (default)
r1 = client.post('/tasks/', json={"title": "Omitted"})
# Explicitly set completed to false
r2 = client.post('/tasks/', json={"title": "Explicit", "completed": false})
assert r1.status_code == 201
assert r2.status_code == 201
assert r1.json()["completed"] is False
assert r2.json()["completed"] is False
assert r1.json()["title"] == "Omitted"
assert r2.json()["title"] == "Explicit"
