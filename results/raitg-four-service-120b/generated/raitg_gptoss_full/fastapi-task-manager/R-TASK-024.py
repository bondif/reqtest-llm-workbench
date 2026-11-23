from fastapi.testclient import TestClient
from app.main import app
from app import models
from app.database import SessionLocal

client = TestClient(app)

# Clean state
db = SessionLocal()
db.query(models.Task).delete()
db.commit()
db.close()

payload = {"title": "Startup Test", "description": "Verify schema", "completed": False}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201
data = response.json()
assert data["title"] == "Startup Test"
assert isinstance(data["id"], int)
assert "created_at" in data

# Verify persistence
response2 = client.get(f"/tasks/{data['id']}")
assert response2.status_code == 200
assert response2.json()["title"] == "Startup Test"

from fastapi.testclient import TestClient
from app.main import app
from app import models
from app.database import SessionLocal

client = TestClient(app)

# Clean state
db = SessionLocal()
db.query(models.Task).delete()
db.commit()
db.close()

# Missing required 'title' field (empty string violates min_length)
invalid_payload = {"title": "", "description": "No title", "completed": False}
resp = client.post("/tasks/", json=invalid_payload)
assert resp.status_code == 422
err = resp.json()
# FastAPI returns a list of errors under 'detail'
assert any('title' in e.get('loc', []) for e in err.get('detail', []))

from fastapi.testclient import TestClient
from app.main import app
from app import models
from app.database import SessionLocal

client = TestClient(app)

# Clean state
db = SessionLocal()
db.query(models.Task).delete()
db.commit()

# Helper to create a task
def create(title):
    payload = {"title": title, "description": "desc", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    return r.json()["id"]

id1 = create("Task A")
id2 = create("Task B")

# limit=1 (minimum allowed)
resp_min = client.get("/tasks/?limit=1")
assert resp_min.status_code == 200
assert len(resp_min.json()) == 1

# limit=1000 (maximum allowed)
resp_max = client.get("/tasks/?limit=1000")
assert resp_max.status_code == 200
assert len(resp_max.json()) == 2

# limit=0 (below minimum) should fail validation
resp_invalid = client.get("/tasks/?limit=0")
assert resp_invalid.status_code == 422

# Cleanup
db.query(models.Task).delete()
db.commit()
db.close()
