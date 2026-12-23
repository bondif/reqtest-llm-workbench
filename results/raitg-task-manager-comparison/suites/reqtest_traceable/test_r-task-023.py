import uuid
import requests
import pytest

BASE_URL = "http://testserver"

@pytest.fixture
def unique_task_title():
    """Generate a unique task title for testing."""
    return f"test-task-{uuid.uuid4()}"

def test_delete_removes_task(unique_task_title):
    # Create a new task
    create_payload = {
        "title": unique_task_title,
        "description": "A task to be deleted",
        "completed": False
    }
    create_resp = requests.post(
        f"{BASE_URL}/tasks/",
        json=create_payload,
        timeout=20
    )
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
    task = create_resp.json()
    task_id = task.get("id")
    assert task_id is not None, "Created task does not contain an id"

    # Verify the task exists
    get_resp = requests.get(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20
    )
    assert get_resp.status_code == 200, f"Expected 200 OK for existing task, got {get_resp.status_code}"
    assert get_resp.json()["id"] == task_id, "Fetched task id does not match created id"

    # Delete the task
    delete_resp = requests.delete(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20
    )
    # The spec documents 204 for successful deletion
    assert delete_resp.status_code == 204, f"Expected 204 No Content on delete, got {delete_resp.status_code}"

    # Subsequent GET should return 404 as per requirement
    get_after_delete_resp = requests.get(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20
    )
    # 404 is expected per the requirement, though not explicitly documented in the spec
    assert get_after_delete_resp.status_code == 404, (
        f"Expected 404 Not Found after deletion, got {get_after_delete_resp.status_code}"
    )
    # Optionally, verify the response body indicates not found (if the service provides such a message)
    # This is not required by the requirement, so we do not assert on the body content.
