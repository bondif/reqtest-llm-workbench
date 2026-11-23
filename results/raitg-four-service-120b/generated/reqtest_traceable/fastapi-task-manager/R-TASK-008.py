import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_get_task_returns_corresponding_task_object():
    """
    The system shall respond to GET /tasks/{task_id} with the corresponding task object.
    This test verifies that:
      1. The response status code indicates success (any 2xx code).
      2. The returned JSON contains an 'id' field that matches the requested task_id.
    """
    # Unique test identifier; the service is expected to return a task object with this id.
    task_id = "test-task-123"

    url = f"{BASE_URL}/tasks/{task_id}"
    response = requests.get(url, timeout=TIMEOUT)

    # Assert that the response is a successful 2xx code.
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # Attempt to parse JSON; if the service does not return JSON, this will raise and fail the test.
    data = response.json()

    # The task object must contain an 'id' field matching the requested identifier.
    assert "id" in data, "Response JSON does not contain an 'id' field"
    assert data["id"] == task_id, f"Returned task id {data['id']} does not match requested {task_id}"

    # Additional fields (e.g., title, description) are not asserted here because they are not
    # specified in the requirement or the OpenAPI spec.  # Uncertainty: exact task schema.
