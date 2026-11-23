from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

# Reset database
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)
client = TestClient(app)

# Create an incomplete task
resp1 = client.post("/tasks/", json={"title": "Task 1", "description": "Desc 1", "completed": false})
assert resp1.status_code == 201
# Create a completed task
resp2 = client.post("/tasks/", json={"title": "Task 2", "description": "Desc 2", "completed": true})
assert resp2.status_code == 201
# Fetch only completed tasks
r = client.get("/tasks/?completed=true")
assert r.status_code == 200
items = r.json()
assert isinstance(items, list)
assert len(items) == 1
assert items[0]["title"] == "Task 2"
assert items[0]["completed"] is True

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

# Reset database
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)
client = TestClient(app)

# Invalid boolean value for completed filter
r = client.get("/tasks/?completed=maybe")
assert r.status_code == 422
detail = r.json().get("detail", [])
assert any("value is not a valid boolean" in str(d) for d in detail)

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

# Reset database
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)
client = TestClient(app)

# Create 101 tasks
for i in range(101):
    resp = client.post("/tasks/", json={"title": f"Task {i}", "description": "desc", "completed": false})
    assert resp.status_code == 201

# Request with limit at maximum allowed (100)
r1 = client.get("/tasks/?limit=100")
assert r1.status_code == 200
assert len(r1.json()) == 100

# Request exceeding the limit should trigger validation error
r2 = client.get("/tasks/?limit=101")
assert r2.status_code == 422
