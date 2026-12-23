import uuid
import requests
import pytest

BASE_URL = "http://testserver"

@pytest.fixture
def create_task():
    """Create a task and return its ID."""
    task_data = {
        "title": f"Test Task {uuid.uuid4()}",
        "description": "Test description"
    }
    resp = requests.post(f"{BASE_URL}/tasks/", json=task_data, timeout=20)
    assert resp.status_code == 201, f"Task creation failed: {resp.status_code} {resp.text}"
    task = resp.json()
    assert "id" in task, "Response missing 'id'"
    return task["id"]

def test_unsupported_method_returns_405(create_task):
    """The system shall respond with HTTP 405 when using an unsupported method against /tasks/{task_id}."""
    task_id = create_task
    url = f"{BASE_URL}/tasks/{task_id}"
    # POST is not supported for this endpoint
    resp = requests.post(url, json={}, timeout=20)
    assert resp.status_code == 405, f"Expected 405 for unsupported method, got {resp.status_code}"
