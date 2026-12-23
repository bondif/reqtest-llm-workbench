import uuid
import requests
import pytest

BASE_URL = "http://testserver"
TIMEOUT = 20  # seconds

def test_delete_nonexistent_task_returns_404():
    """
    The system shall respond with HTTP 404 when DELETE targets a non-existent task id.
    """
    # Create a unique task to ensure we have a known id to delete.
    unique_title = f"test task {uuid.uuid4()}"
    create_resp = requests.post(
        f"{BASE_URL}/tasks/",
        json={"title": unique_title},
        timeout=TIMEOUT,
    )
    assert create_resp.status_code == 201, f"Task creation failed: {create_resp.status_code}"
    task_id = create_resp.json()["id"]

    # Delete the task once – should succeed with 204.
    delete_resp = requests.delete(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=TIMEOUT,
    )
    assert delete_resp.status_code == 204, f"First delete failed: {delete_resp.status_code}"

    # Delete the same task again – should now be non-existent and return 404.
    delete_again_resp = requests.delete(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=TIMEOUT,
    )
    assert delete_again_resp.status_code == 404, (
        f"Expected 404 for non-existent task id, got {delete_again_resp.status_code}"
    )
