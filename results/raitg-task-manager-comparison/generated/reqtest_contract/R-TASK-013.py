import uuid
import requests
import pytest

BASE_URL = "http://testserver"

def test_delete_task_confirmation_body():
    """
    Test that deleting a task returns a confirmation body and the task is no longer retrievable.
    """
    # Create a unique task
    task_title = f"test task {uuid.uuid4()}"
    create_resp = requests.post(
        f"{BASE_URL}/tasks/",
        json={"title": task_title},
        timeout=20,
    )
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
    create_data = create_resp.json()
    assert "id" in create_data, "Response JSON must contain 'id' field"
    task_id = create_data["id"]

    # Delete the task
    delete_resp = requests.delete(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20,
    )
    # The OpenAPI spec documents 204 as the success response for DELETE
    assert delete_resp.status_code == 204, f"Expected 204 No Content, got {delete_resp.status_code}"
    # Requirement specifies a confirmation body; assert that the body is not empty
    assert delete_resp.content, "Expected a confirmation body in DELETE response, but got empty content"

    # Attempt to retrieve the deleted task
    get_resp = requests.get(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20,
    )
    # The spec lists 422 as the error response for GET; we assume this is used for not-found
    assert get_resp.status_code == 422, f"Expected 422 Validation Error for missing task, got {get_resp.status_code}"
    # Optional: check that the error response contains a message (not required by spec)
    # error_data = get_resp.json()
    # assert "detail" in error_data, "Error response should contain a 'detail' field"
    # Note: The spec does not define the error body structure, so we do not assert on it.
