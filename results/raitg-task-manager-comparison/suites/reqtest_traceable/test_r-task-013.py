import uuid
import pytest
import requests

BASE_URL = "http://testserver"

def test_delete_task_returns_confirmation_body():
    """
    Test that deleting a task returns a confirmation body as required.
    """
    # Create a unique task
    task_title = f"Test Task {uuid.uuid4()}"
    create_payload = {
        "title": task_title,
        "description": "Test description",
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
    assert task_id is not None, "Created task does not contain an 'id' field"

    # Delete the task
    delete_resp = requests.delete(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20
    )
    # The OpenAPI spec documents a 204 No Content response for DELETE
    assert delete_resp.status_code == 204, f"Expected 204 No Content, got {delete_resp.status_code}"

    # Requirement: the system shall delete the task and respond with a confirmation body
    # The spec does not define a body for 204, but the requirement explicitly expects one.
    # We therefore assert that the response body is not empty.
    # Note: The exact content of the confirmation body is unspecified; we only check for presence.
    assert delete_resp.text, "Expected a confirmation body in the DELETE response, but body was empty"

    # Optional: Verify that the task is indeed deleted by attempting to retrieve it
    # The spec does not define a 404 response for GET on a non-existent task,
    # so we only check that the status is not 200.
    get_resp = requests.get(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20
    )
    assert get_resp.status_code != 200, f"Expected task to be deleted, but GET returned {get_resp.status_code}"
    # If the service returns 404 or 422, the test will pass; if it still returns 200, the test fails.
