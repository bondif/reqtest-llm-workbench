import uuid
import pytest
import requests

BASE_URL = "http://testserver"
TIMEOUT = 20  # seconds


def create_task(title: str, description: str = None, completed: bool = False):
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    payload["completed"] = completed
    response = requests.post(
        f"{BASE_URL}/tasks/",
        json=payload,
        timeout=TIMEOUT,
    )
    assert response.status_code == 201, f"Expected 201 Created, got {response.status_code}"
    data = response.json()
    assert isinstance(data, dict), "Response body should be a JSON object"
    assert "id" in data, "Response JSON should contain 'id'"
    return data["id"]


def delete_task(task_id: int):
    response = requests.delete(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=TIMEOUT,
    )
    assert response.status_code == 204, f"Expected 204 No Content on delete, got {response.status_code}"


def get_task(task_id: int):
    response = requests.get(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=TIMEOUT,
    )
    return response


@pytest.mark.timeout(TIMEOUT)
def test_task_not_found_after_deletion():
    """
    Test that the system responds with HTTP 404 and detail 'Task not found'
    when a task ID does not exist.
    """
    # Create a unique task
    unique_title = f"Test Task {uuid.uuid4()}"
    task_id = create_task(unique_title)

    # Delete the task
    delete_task(task_id)

    # Attempt to retrieve the deleted task
    response = get_task(task_id)

    # Assert that the status code is 404
    assert response.status_code == 404, f"Expected 404 Not Found, got {response.status_code}"

    # Assert that the response is JSON
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response body is not valid JSON")

    # Assert that the JSON contains a 'detail' field
    assert isinstance(data, dict), "Response JSON should be an object"
    assert "detail" in data, "Response JSON should contain 'detail' key"

    # Assert that the detail message matches the requirement
    expected_detail = "Task not found"
    actual_detail = data["detail"]
    assert actual_detail == expected_detail, (
        f"Expected detail '{expected_detail}', got '{actual_detail}'"
    )
