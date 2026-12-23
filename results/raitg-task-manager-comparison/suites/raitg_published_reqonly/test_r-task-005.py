from app.main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)
prefix = uuid.uuid4().hex[:8]
titles = [f"{prefix}_ep_{i}" for i in range(5)]
for t in titles:
    r = client.post("/tasks/", json={"title": t, "description": "", "completed": False})
    assert r.status_code == 201 or r.status_code == 200

r = client.get("/tasks/?skip=2&limit=2")
assert r.status_code == 200
data = r.json()
returned_titles = [item["title"] for item in data]
assert len(returned_titles) >= 2
assert returned_titles[0] == titles[2]
assert returned_titles[1] == titles[3]
assert len(data) == 2


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)
r = client.get("/tasks/?skip=-1&limit=5")
assert r.status_code == 422
body = r.json()
assert "detail" in body


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)
r = client.get("/tasks/?skip=0&limit=-1")
assert r.status_code == 422
body = r.json()
assert "detail" in body


from app.main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)
prefix = uuid.uuid4().hex[:8]
titles = [f"{prefix}_bva_{i}" for i in range(3)]
for t in titles:
    r = client.post("/tasks/", json={"title": t, "description": "", "completed": False})
    assert r.status_code in (200, 201)

r = client.get("/tasks/?skip=0&limit=1")
assert r.status_code == 200
data = r.json()
assert len(data) == 1
assert data[0]["title"] == titles[0]


from app.main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)
prefix = uuid.uuid4().hex[:8]
titles = [f"{prefix}_bva_skip_{i}" for i in range(3)]
for t in titles:
    r = client.post("/tasks/", json={"title": t, "description": "", "completed": False})
    assert r.status_code in (200, 201)

all_r = client.get("/tasks/?skip=0&limit=1000")
all_data = all_r.json()
total = len(all_data)

r = client.get(f"/tasks/?skip={total}&limit=10")
assert r.status_code == 200
data = r.json()
assert data == []
assert len(data) == 0


from app.main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)
prefix = uuid.uuid4().hex[:8]
for i in range(2):
    r = client.post("/tasks/", json={"title": f"{prefix}_lim0_{i}", "description": "", "completed": False})
    assert r.status_code in (200, 201)

r = client.get("/tasks/?skip=0&limit=0")
assert r.status_code == 200
data = r.json()
assert data == []
assert len(data) == 0


from app.main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)
prefix = uuid.uuid4().hex[:8]
titles = [f"{prefix}_s1_{i}" for i in range(3)]
for t in titles:
    r = client.post("/tasks/", json={"title": t, "description": "", "completed": False})
    assert r.status_code in (200, 201)

r = client.get("/tasks/?skip=1&limit=10")
assert r.status_code == 200
data = r.json()
returned_titles = [item["title"] for item in data]
assert titles[0] not in returned_titles
assert titles[1] in returned_titles
assert titles[2] in returned_titles
assert returned_titles[0] == titles[1]


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)
r = client.get("/tasks/?skip=abc&limit=5")
assert r.status_code == 422
body = r.json()
assert "detail" in body


from app.main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)
prefix = uuid.uuid4().hex[:8]
titles = [f"{prefix}_dt_{i}" for i in range(4)]
for t in titles:
    r = client.post("/tasks/", json={"title": t, "description": "", "completed": False})
    assert r.status_code in (200, 201)

r = client.get("/tasks/?skip=1&limit=100")
assert r.status_code == 200
data = r.json()
returned_titles = [item["title"] for item in data]
assert titles[0] not in returned_titles
assert titles[1] in returned_titles
assert titles[2] in returned_titles
assert titles[3] in returned_titles
assert len([t for t in returned_titles if t.startswith(prefix)]) == 3
