import uuid

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def generate_nonexistent_task_id():
    """
    Generate a task identifier that is highly unlikely to exist.
    The exact format of task IDs is not documented, so we use a UUID string.
    """
    return str(uuid.uuid4())


@pytest.mark.parametrize("task_id", [generate_nonexistent_task_id()])
def test_delete_nonexistent_task_returns_404(task_id):
    """
    Requirement: The system shall respond with HTTP 404 when DELETE targets a non-existent task id.
    """
    # Uncertainty: The exact DELETE endpoint path is not specified in the OpenAPI spec.
    # Assuming a conventional REST pattern: /tasks/{id}
    url = f"{BASE_URL}/tasks/{task_id}"
    response = requests.delete(url, timeout=TIMEOUT)

    # Assert that the response status code is 404 as required.
    assert response.status_code == 404, f"Expected 404 for non-existent task, got {response.status_code}"
