import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def generate_unique_task_payload():
    """Create a task payload without the 'completed' field."""
    return {
        "title": f"Test Task {uuid.uuid4()}",
        "description": "Automatically generated task for testing default behavior",
        # 'completed' intentionally omitted per requirement
    }


@pytest.fixture
def created_task():
    """Create a task for the test and ensure it is cleaned up afterwards if needed."""
    payload = generate_unique_task_payload()
    response = requests.post(
        f"{BASE_URL}/tasks/",
        json=payload,
        timeout=TIMEOUT,
    )
    # The service should respond with a 2xx status for successful creation.
    assert response.status_code // 100 == 2, f"Unexpected status code: {response.status_code}"
    data = response.json()
    yield data
    # Optional cleanup: attempt to delete the created task if an identifier is returned.
    task_id = data.get("id")
    if task_id:
        try:
            requests.delete(f"{BASE_URL}/tasks/{task_id}", timeout=TIMEOUT)
        except Exception:
            pass  # Cleanup failures should not affect test outcome.


def test_default_completed_field(created_task):
    """
    Verify that when the 'completed' field is omitted in a POST /tasks/ request,
    the service defaults it to False.
    """
    task = created_task

    # The requirement states the default should be false.
    # Uncertainty: the exact key name and type in the response are assumed to be 'completed' and boolean.
    assert "completed" in task, "Response does not contain 'completed' field"
    assert task["completed"] is False, f"Expected 'completed' to be False, got {task['completed']}"
