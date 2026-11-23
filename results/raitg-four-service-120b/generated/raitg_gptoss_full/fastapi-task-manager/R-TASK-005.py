from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app import models

# clean DB
session = SessionLocal()
session.query(models.Task).delete()
session.commit()
session.close()

client = TestClient(app)

# create 5 tasks
ids = []
for i in range(5):
    resp = client.post("/tasks/", json={"title": f"Task {i}", "description": f"Desc {i}", "completed": False})
    assert resp.status_code == 201
    ids.append(resp.json()["id"])

# request pagination skip=2 limit=2
resp = client.get(f"/tasks/?skip=2&limit=2")
assert resp.status_code == 200
data = resp.json()
assert isinstance(data, list)
assert len(data) == 2
assert data[0]["id"] == ids[2]
assert data[1]["id"] == ids[3]

from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app import models

# clean DB
session = SessionLocal()
session.query(models.Task).delete()
session.commit()
session.close()

client = TestClient(app)

# invalid limit 0 (below ge=1)
resp = client.get("/tasks/?skip=0&limit=0")
assert resp.status_code == 422
# ensure the validation error mentions the 'limit' field
assert any('limit' in str(item).lower() for item in resp.json().get('detail', []))

from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app import models

# clean DB
session = SessionLocal()
session.query(models.Task).delete()
session.commit()
session.close()

client = TestClient(app)

# create 3 tasks
ids = []
for i in range(3):
    resp = client.post("/tasks/", json={"title": f"B{i}", "description": "", "completed": False})
    assert resp.status_code == 201
    ids.append(resp.json()["id"])

# limit=1 (lower bound)
resp1 = client.get("/tasks/?skip=0&limit=1")
assert resp1.status_code == 200
data1 = resp1.json()
assert len(data1) == 1
assert data1[0]["id"] == ids[0]

# limit=1000 (upper bound)
resp2 = client.get("/tasks/?skip=0&limit=1000")
assert resp2.status_code == 200
data2 = resp2.json()
assert len(data2) == 3
assert [t["id"] for t in data2] == ids
