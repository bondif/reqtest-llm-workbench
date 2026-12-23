import uuid
import pytest
import requests

BASE_URL = "http://testserver"

def test_delete_task_idempotency():
    """
    Test that a subsequent DELETE request on the same task_id returns HTTP 404.
    The test creates a unique task, deletes it once (expecting 204), then deletes it again
    (expecting 404 as per the requirement). Any deviation from these status codes will
    cause the test to fail, indicating a defect in the implementation.
    """
    # Create a unique task to avoid collisions with existing data
    task_payload = {
        "title": f"test task {uuid.uuid4()}",
        "description": "Task created for delete idempotency test",
        "completed": False
    }

    # POST /tasks/ should return 201 Created
    create_resp = requests.post(
        f"{BASE_URL}/tasks/",
        json=task_payload,
        timeout=20
    )
    assert create_resp.status_code == 201, (
        f"Expected 201 Created when creating a task, got {create_resp.status_code}"
    )
    task = create_resp.json()
    task_id = task["id"]

    # First DELETE should succeed with 204 No Content
    delete_resp1 = requests.delete(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20
    )
    assert delete_resp1.status_code == 204, (
        f"Expected 204 No Content on first delete, got {delete_resp1.status_code}"
    )

    # Second DELETE on the same task_id should return 404 Not Found
    delete_resp2 = requests.delete(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20
    )
    assert delete_resp2.status_code == 404, (
        f"Expected 404 Not Found on subsequent delete, got {delete_resp2.status_code}"
    )
    # Note: The OpenAPI spec does not document a 404 response for DELETE, but the
    # requirement explicitly states that the system shall return 404 for subsequent
    # DELETE calls on the same task_id. This assertion directly tests that behavior.
