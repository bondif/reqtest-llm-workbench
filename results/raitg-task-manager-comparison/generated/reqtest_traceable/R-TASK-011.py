import uuid
import pytest
import requests

BASE_URL = "http://testserver"
TIMEOUT = 20  # seconds

def test_put_nonexistent_task_returns_404():
    """
    The system shall respond with HTTP 404 when PUT targets a non-existent task id.
    """
    # Create a unique task to ensure we have a known id to delete.
    unique_title = f"test-task-{uuid.uuid4()}"
    create_payload = {"title": unique_title, "description": "temporary task for testing"}
    create_resp = requests.post(
        f"{BASE_URL}/tasks/",
        json=create_payload,
        timeout=TIMEOUT,
    )
    assert create_resp.status_code == 201, f"Task creation failed: {create_resp.status_code} {create_resp.text}"
    task_id = create_resp.json()["id"]

    # Delete the task to guarantee the id no longer exists.
    delete_resp = requests.delete(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=TIMEOUT,
    )
    assert delete_resp.status_code == 204, f"Task deletion failed: {delete_resp.status_code} {delete_resp.text}"

    # Attempt to update the now-nonexistent task.
    update_payload = {"title": "updated title"}
    update_resp = requests.put(
        f"{BASE_URL}/tasks/{task_id}",
        json=update_payload,
        timeout=TIMEOUT,
    )
    # The requirement explicitly states a 404 response for non-existent ids.
    assert update_resp.status_code == 404, (
        f"Expected 404 for updating non-existent task, got {update_resp.status_code} "
        f"with body: {update_resp.text}"
    )
    # No further assertions are made to avoid testing undocumented behavior.
