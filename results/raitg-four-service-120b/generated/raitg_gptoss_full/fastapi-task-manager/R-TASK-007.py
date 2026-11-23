from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

# create a task
payload = {"title": "PosTask", "description": "positive case", "completed": False}
resp_create = client.post("/tasks/", json=payload)
assert resp_create.status_code == 201
created = resp_create.json()
assert created["title"] == "PosTask"
created_id = created["id"]

# fetch with limit=1
resp_get = client.get("/tasks/?limit=1")
assert resp_get.status_code == 200
tasks = resp_get.json()
assert isinstance(tasks, list)
assert len(tasks) >= 1
found = any(t["id"] == created_id and t["title"] == "PosTask" for t in tasks)
assert found

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

resp = client.get("/tasks/?limit=1001")
assert resp.status_code == 422
body = resp.json()
assert "detail" in body
# FastAPI validation error includes a message with the max value (1000)
assert any("less than or equal to 1000" in str(item).lower() for item in body["detail"])

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

resp = client.get("/tasks/?limit=1000")
assert resp.status_code == 200
tasks = resp.json()
assert isinstance(tasks, list)
