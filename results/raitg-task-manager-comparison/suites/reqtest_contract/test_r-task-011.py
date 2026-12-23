import uuid
import requests
import pytest

BASE_URL = "http://testserver"

def test_put_nonexistent_task_returns_404():
    """
    Test that updating a non-existent task returns HTTP 404.
    """
    # Create a unique task to obtain a valid ID
    unique_title = f"Test Task {uuid.uuid4()}"
    create_resp = requests.post(
        f"{BASE_URL}/tasks/",
        json={"title": unique_title},
        timeout=20,
    )
    assert create_resp.status_code == 201, (
        f"Expected 201 Created when creating a task, got {create_resp.status_code}"
    )
    task = create_resp.json()
    task_id = task["id"]

    # Delete the task to ensure the ID no longer exists
    delete_resp = requests.delete(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20,
    )
    assert delete_resp.status_code == 204, (
        f"Expected 204 No Content when deleting a task, got {delete_resp.status_code}"
    )

    # Attempt to update the deleted (non-existent) task
    update_resp = requests.put(
        f"{BASE_URL}/tasks/{task_id}",
        json={"title": "Updated Title"},
        timeout=20,
    )
    assert update_resp.status_code == 404, (
        f"Expected 404 Not Found when updating a non-existent task, got {update_resp.status_code}"
    )
    # The response body for a 404 is not specified in the OpenAPI spec; no assertion on content.
