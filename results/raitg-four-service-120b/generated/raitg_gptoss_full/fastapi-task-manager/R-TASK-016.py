from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
payload = {"title": "Sample Task", "description": "A task without completed"}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 201, f"Expected 201, got {resp.status_code}"
data = resp.json()
assert data["title"] == "Sample Task"
assert data["description"] == "A task without completed"
assert data["completed"] is False
# cleanup
client.delete(f"/tasks/{data['id']}")

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
payload = {"description": "No title provided"}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 422, f"Expected 422, got {resp.status_code}"
errors = resp.json()
assert any(err.get("loc") == ["body", "title"] for err in errors.get("detail", [])), "Missing title error not found in response"


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
# Task with explicit completed true
payload_true = {"title": "Done Task", "description": "Explicit true", "completed": True}
resp_true = client.post("/tasks/", json=payload_true)
assert resp_true.status_code == 201, f"Expected 201 for true task, got {resp_true.status_code}"
data_true = resp_true.json()
assert data_true["completed"] is True, "Completed flag should be True when supplied"
# Task without completed (default false)
payload_false = {"title": "Pending Task", "description": "Omitted completed"}
resp_false = client.post("/tasks/", json=payload_false)
assert resp_false.status_code == 201, f"Expected 201 for default task, got {resp_false.status_code}"
data_false = resp_false.json()
assert data_false["completed"] is False, "Completed flag should default to False when omitted"
# cleanup both tasks
client.delete(f"/tasks/{data_true['id']}")
client.delete(f"/tasks/{data_false['id']}")
