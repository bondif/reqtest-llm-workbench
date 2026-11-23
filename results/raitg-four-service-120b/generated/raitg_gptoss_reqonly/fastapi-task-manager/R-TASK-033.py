from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get("/tasks/")
assert response.status_code == 200
assert response.json() == []

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {"description": "Missing title field"}
response = client.post("/tasks/", json=payload)
assert response.status_code == 422
detail = response.json().get("detail", [])
assert any("title" in err.get("msg", "") for err in detail)

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {"title": "BoundaryTask", "description": "first task"}
post_resp = client.post("/tasks/", json=payload)
assert post_resp.status_code == 201
created = post_resp.json()
assert created.get("title") == "BoundaryTask"
assert "id" in created
get_resp = client.get("/tasks/")
assert get_resp.status_code == 200
tasks = get_resp.json()
assert isinstance(tasks, list)
assert len(tasks) == 1
assert tasks[0].get("id") == created["id"]
assert tasks[0].get("title") == "BoundaryTask"
