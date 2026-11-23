import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def _is_success(response: requests.Response) -> bool:
    """Return True for any 2xx status code."""
    return 200 <= response.status_code < 300


def test_get_tasks_returns_empty_after_deleting_all():
    """
    The system shall leave GET /tasks/ returning [] after every task has been deleted.
    """
    # 1. Retrieve the current list of tasks
    resp = requests.get(f"{BASE_URL}/tasks/", timeout=20)
    assert _is_success(resp), f"GET /tasks/ failed with status {resp.status_code}"
    try:
        tasks = resp.json()
    except ValueError:
        pytest.fail("GET /tasks/ did not return valid JSON")

    # The endpoint must return a JSON list (even if empty)
    assert isinstance(tasks, list), "GET /tasks/ should return a JSON list"

    # 2. Delete each task that exists
    for task in tasks:
        # Uncertainty: the identifier field is not documented; assuming 'id'.
        task_id = task.get("id")
        if task_id is None:
            # If we cannot determine an identifier, we cannot delete this task.
            # This uncertainty is noted rather than causing a false failure.
            continue

        del_resp = requests.delete(f"{BASE_URL}/tasks/{task_id}", timeout=20)
        assert _is_success(del_resp), f"DELETE /tasks/{task_id} failed with status {del_resp.status_code}"

    # 3. Verify that the task list is now empty
    final_resp = requests.get(f"{BASE_URL}/tasks/", timeout=20)
    assert _is_success(final_resp), f"GET /tasks/ after deletions failed with status {final_resp.status_code}"
    try:
        final_tasks = final_resp.json()
    except ValueError:
        pytest.fail("GET /tasks/ after deletions did not return valid JSON")

    assert isinstance(final_tasks, list), "GET /tasks/ after deletions should return a JSON list"
    assert final_tasks == [], "GET /tasks/ should return [] after all tasks have been deleted"
