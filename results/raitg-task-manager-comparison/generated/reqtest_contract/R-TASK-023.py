import uuid
import pytest
import requests

BASE_URL = "http://testserver"
TIMEOUT = 20  # seconds


def test_task_deletion_removes_row():
    """
    Test that deleting a task removes it from the system so that subsequent GET returns 404.
    """
    # Create a unique task
    task_title = f"test-task-{uuid.uuid4()}"
    create_payload = {"title": task_title}
    create_resp = requests.post(
        f"{BASE_URL}/tasks/",
        json=create_payload,
        timeout=TIMEOUT,
    )
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
    task_data = create_resp.json()
    task_id = task_data.get("id")
    assert task_id is not None, "Response JSON does not contain 'id'"

    # Verify the task can be retrieved
    get_resp = requests.get(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=TIMEOUT,
    )
    assert get_resp.status_code == 200, f"Expected 200 OK, got {get_resp.status_code}"
    retrieved_data = get_resp.json()
    assert retrieved_data.get("title") == task_title, "Retrieved task title does not match"

    # Delete the task
    # NOTE: The OpenAPI spec provided does not declare a DELETE operation for /tasks/{task_id}.
    # The requirement explicitly states that deleted rows should be removed, so we assume the
    # service implements a DELETE endpoint even if it is not documented.
    delete_resp = requests.delete(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=TIMEOUT,
    )
    # Accept any 2xx success code for deletion
    assert 200 <= delete_resp.status_code < 300, (
        f"Expected 2xx success on delete, got {delete_resp.status_code}"
    )

    # Verify that the task is no longer retrievable
    get_after_delete_resp = requests.get(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=TIMEOUT,
    )
    assert get_after_delete_resp.status_code == 404, (
        f"Expected 404 Not Found after deletion, got {get_after_delete_resp.status_code}"
    )
    # Optionally, check that the response body indicates a not found error
    # (the exact structure is not specified in the spec, so we only check status code).
