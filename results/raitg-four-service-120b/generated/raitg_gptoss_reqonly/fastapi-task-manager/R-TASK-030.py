from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# create first task with client‑supplied id
payload1 = {"id": 999, "title": "Task A", "description": "First"}
r1 = client.post("/tasks/", json=payload1)
assert r1.status_code == 201
data1 = r1.json()
assert isinstance(data1.get("id"), int)
assert data1["title"] == "Task A"
assert data1["description"] == "First"
assert data1["id"] != 999

# create second task without id
payload2 = {"title": "Task B", "description": "Second"}
r2 = client.post("/tasks/", json=payload2)
assert r2.status_code == 201
data2 = r2.json()
assert isinstance(data2.get("id"), int)
assert data2["id"] != data1["id"]

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

payload = {"description": "No title"}
r = client.post("/tasks/", json=payload)
assert r.status_code == 422
json_body = r.json()
assert any("title" in err.get("msg", "") for err in json_body.get("detail", []))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

r1 = client.post("/tasks/", json={"title": "Base", "description": "base"})
assert r1.status_code == 201
id1 = r1.json()["id"]

r2 = client.post("/tasks/", json={"title": "Next", "description": "next"})
assert r2.status_code == 201
id2 = r2.json()["id"]
assert id2 == id1 + 1
