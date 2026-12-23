import uuid
import requests
import pytest

BASE_URL = "http://testserver"

def test_task_not_found_returns_404_detail():
    """
    Test that requesting a non-existent task ID returns HTTP 404 with detail 'Task not found'.
    This verifies the requirement: "The system shall respond with HTTP 404 and detail 'Task not found' when the id does not exist."
    """
    # Create a unique task to ensure we have a known ID to delete later.
    unique_title = f"temp task {uuid.uuid4()}"
    create_resp = requests.post(
        f"{BASE_URL}/tasks/",
        json={"title": unique_title},
        timeout=20,
    )
    # The spec defines a 201 response for successful creation.
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
    task_data = create_resp.json()
    task_id = task_data.get("id")
    assert task_id is not None, "Created task response missing 'id' field"

    # Delete the task to guarantee the ID no longer exists.
    delete_resp = requests.delete(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20,
    )
    # The spec defines a 204 response for successful deletion.
    assert delete_resp.status_code == 204, f"Expected 204 No Content on delete, got {delete_resp.status_code}"

    # Now request the deleted task; it should not exist.
    get_resp = requests.get(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20,
    )
    # The requirement specifies a 404 response with a specific detail message.
    assert get_resp.status_code == 404, f"Expected 404 Not Found for non-existent task, got {get_resp.status_code}"
    # Parse JSON body; the spec does not define the error schema, but the requirement expects a 'detail' field.
    try:
        error_body = get_resp.json()
    except ValueError:
        pytest.fail("Response body is not valid JSON")
    # Ensure the 'detail' key exists and matches the expected message.
    assert "detail" in error_body, "Error response missing 'detail' field"
    assert error_body["detail"] == "Task not found", (
        f"Expected detail 'Task not found', got {error_body['detail']}"
    )
