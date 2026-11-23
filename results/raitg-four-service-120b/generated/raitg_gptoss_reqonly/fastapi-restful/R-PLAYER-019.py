from main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)

# POST a valid player
payload = {"name": f"TestPlayer-{uuid.uuid4()}", "age": 25}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
created = resp.json()
assert isinstance(created, dict)
assert "id" in created
assert created["name"] == payload["name"]
assert created["age"] == payload["age"]

# GET the same player
pid = created["id"]
resp2 = client.get(f"/players/{pid}")
assert resp2.status_code == 200
fetched = resp2.json()
assert fetched == created

from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

# Payload without required 'name'
bad_payload = {"age": 30}
resp = client.post("/players/", json=bad_payload)
# FastAPI uses 422 for validation errors; some implementations may use 400
assert resp.status_code in (422, 400)
body = resp.json()
# FastAPI validation errors expose a 'detail' list; ensure it mentions 'name'
assert isinstance(body, dict)
assert "detail" in body
assert any("name" in str(item).lower() for item in body["detail"])


from main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)

# Age at lower boundary (0)
payload = {"name": f"Boundary-{uuid.uuid4()}", "age": 0}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
created = resp.json()
assert created["age"] == 0
assert created["name"] == payload["name"]

# Verify persistence via GET
pid = created["id"]
resp2 = client.get(f"/players/{pid}")
assert resp2.status_code == 200
fetched = resp2.json()
assert fetched["age"] == 0
assert fetched["name"] == payload["name"]
