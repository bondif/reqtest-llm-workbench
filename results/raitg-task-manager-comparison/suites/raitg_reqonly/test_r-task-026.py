from app import app
import httpx

with httpx.Client(app=app) as client:
    # Create a task to ensure the endpoint exists
    resp = client.post("/tasks", json={"title":"Test Task","description":"Test"})
    assert resp.status_code == 201, f"Task creation failed: {resp.text}"
    task_id = resp.json()["id"]
    # Send PATCH request to unsupported method
    resp = client.patch(f"/tasks/{task_id}")
    assert resp.status_code == 405, f"Expected 405, got {resp.status_code}"

from app import app
import httpx

with httpx.Client(app=app) as client:
    # Create a task to ensure the endpoint exists
    resp = client.post("/tasks", json={"title":"Test Task","description":"Test"})
    assert resp.status_code == 201, f"Task creation failed: {resp.text}"
    task_id = resp.json()["id"]
    # Send PATCH request to unsupported method
    resp = client.patch(f"/tasks/{task_id}")
    assert resp.status_code != 200, f"Expected status not 200, got {resp.status_code}"

from app import app
import httpx

with httpx.Client(app=app) as client:
    # Use boundary task_id 0
    resp = client.patch("/tasks/0")
    assert resp.status_code == 405, f"Expected 405 for boundary task_id, got {resp.status_code}"
