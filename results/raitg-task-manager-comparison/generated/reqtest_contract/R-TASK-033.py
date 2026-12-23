import pytest
import requests

BASE_URL = "http://testserver"
TIMEOUT = 20  # seconds per request


def test_get_tasks_empty_when_no_tasks_exist():
    """
    The system shall return an empty JSON array on GET /tasks/ when no tasks exist.
    This test ensures that after deleting all existing tasks, a subsequent GET
    request returns an empty list with a 200 OK status code.
    """
    # Retrieve current tasks
    response = requests.get(f"{BASE_URL}/tasks/", timeout=TIMEOUT)
    assert response.status_code == 200, f"Expected 200 OK, got {response.status_code}"
    tasks = response.json()
    assert isinstance(tasks, list), f"Expected list, got {type(tasks)}"

    # Delete each existing task to guarantee an empty state
    for task in tasks:
        # The OpenAPI spec defines 'id' as an integer for each task
        task_id = task.get("id")
        assert task_id is not None, "Task missing 'id' field"
        delete_resp = requests.delete(f"{BASE_URL}/tasks/{task_id}", timeout=TIMEOUT)
        assert delete_resp.status_code == 204, (
            f"Expected 204 No Content on delete, got {delete_resp.status_code}"
        )

    # Verify that the task list is now empty
    final_response = requests.get(f"{BASE_URL}/tasks/", timeout=TIMEOUT)
    assert final_response.status_code == 200, f"Expected 200 OK, got {final_response.status_code}"
    final_tasks = final_response.json()
    assert isinstance(final_tasks, list), f"Expected list, got {type(final_tasks)}"
    assert final_tasks == [], f"Expected empty list, got {final_tasks}"
