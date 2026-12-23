import uuid
import requests
import pytest

BASE_URL = "http://testserver"

def test_delete_nonexistent_task_returns_404():
    """
    The system shall respond with HTTP 404 when DELETE targets a non-existent task id.
    """
    # Create a unique task to ensure we have a known id to delete
    task_title = f"Test Task {uuid.uuid4()}"
    create_payload = {"title": task_title}
    create_resp = requests.post(
        f"{BASE_URL}/tasks/",
        json=create_payload,
        timeout=20,
    )
    assert create_resp.status_code == 201, f"Unexpected status on task creation: {create_resp.status_code}"
    task = create_resp.json()
    task_id = task["id"]

    # Delete the task – should succeed with 204
    delete_resp = requests.delete(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20,
    )
    assert delete_resp.status_code == 204, f"Unexpected status on task deletion: {delete_resp.status_code}"

    # Attempt to delete the same task again – should be non-existent
    delete_again_resp = requests.delete(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20,
    )
    # The requirement specifies a 404 response for non-existent task id
    assert delete_again_resp.status_code == 404, (
        f"Expected 404 for deleting non-existent task id {task_id}, "
        f"got {delete_again_resp.status_code}"
    )
    # Optional: verify that the response body is empty or contains an error message
    # (not required by the specification, so we do not assert on it)
    # If the service returns a different error code (e.g., 422), the test will fail,
    # indicating a defect in the implementation.
