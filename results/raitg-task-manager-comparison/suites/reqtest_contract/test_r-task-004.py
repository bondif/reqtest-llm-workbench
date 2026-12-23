import uuid
import pytest
import requests

BASE_URL = "http://testserver"

def test_get_tasks_skip_and_limit():
    """
    Test that GET /tasks/ returns all tasks and honours optional skip and limit query parameters.
    """
    # Create three unique tasks
    created_tasks = []
    for i in range(3):
        payload = {
            "title": f"test-task-{uuid.uuid4()}",
            # description and completed are optional; omitted for simplicity
        }
        resp = requests.post(f"{BASE_URL}/tasks/", json=payload, timeout=20)
        assert resp.status_code == 201, f"POST /tasks/ failed with status {resp.status_code}"
        task = resp.json()
        # Verify required fields are present
        assert "id" in task, "Task response missing 'id'"
        assert "title" in task, "Task response missing 'title'"
        assert "created_at" in task, "Task response missing 'created_at'"
        created_tasks.append(task)

    # Helper to extract ids from a list of task dicts
    def ids(tasks_list):
        return [t["id"] for t in tasks_list]

    # 1. GET /tasks/ without parameters should return all tasks
    resp_all = requests.get(f"{BASE_URL}/tasks/", timeout=20)
    assert resp_all.status_code == 200, f"GET /tasks/ failed with status {resp_all.status_code}"
    tasks_all = resp_all.json()
    assert isinstance(tasks_all, list), "Response is not a JSON array"
    assert len(tasks_all) == len(created_tasks), "Number of tasks returned does not match created tasks"

    # Verify each returned task has required fields
    for t in tasks_all:
        assert "id" in t, "Returned task missing 'id'"
        assert "title" in t, "Returned task missing 'title'"
        assert "created_at" in t, "Returned task missing 'created_at'"

    # 2. GET /tasks/?skip=1 should skip the first task
    resp_skip = requests.get(f"{BASE_URL}/tasks/", params={"skip": 1}, timeout=20)
    assert resp_skip.status_code == 200, f"GET /tasks/?skip=1 failed with status {resp_skip.status_code}"
    tasks_skip = resp_skip.json()
    assert isinstance(tasks_skip, list), "Response to skip is not a JSON array"
    # Assuming tasks are returned in creation order; if not, this test may be nondeterministic
    # Comment: The OpenAPI spec does not guarantee order, but the requirement implies skip/limit are honoured
    assert len(tasks_skip) == len(created_tasks) - 1, "Skip did not return the expected number of tasks"
    assert ids(tasks_skip) == ids(created_tasks[1:]), "Skip did not return the expected subset of tasks"

    # 3. GET /tasks/?limit=2 should return only the first two tasks
    resp_limit = requests.get(f"{BASE_URL}/tasks/", params={"limit": 2}, timeout=20)
    assert resp_limit.status_code == 200, f"GET /tasks/?limit=2 failed with status {resp_limit.status_code}"
    tasks_limit = resp_limit.json()
    assert isinstance(tasks_limit, list), "Response to limit is not a JSON array"
    assert len(tasks_limit) == 2, "Limit did not return the expected number of tasks"
    assert ids(tasks_limit) == ids(created_tasks[:2]), "Limit did not return the expected subset of tasks"

    # 4. GET /tasks/?skip=1&limit=1 should return the second task only
    resp_skip_limit = requests.get(f"{BASE_URL}/tasks/", params={"skip": 1, "limit": 1}, timeout=20)
    assert resp_skip_limit.status_code == 200, f"GET /tasks/?skip=1&limit=1 failed with status {resp_skip_limit.status_code}"
    tasks_skip_limit = resp_skip_limit.json()
    assert isinstance(tasks_skip_limit, list), "Response to skip+limit is not a JSON array"
    assert len(tasks_skip_limit) == 1, "Skip+limit did not return the expected number of tasks"
    assert ids(tasks_skip_limit) == [created_tasks[1]["id"]], "Skip+limit did not return the expected task"

    # Clean up: delete the created tasks (optional, depends on test environment)
    for t in created_tasks:
        del_resp = requests.delete(f"{BASE_URL}/tasks/{t['id']}", timeout=20)
        assert del_resp.status_code == 204, f"DELETE /tasks/{t['id']} failed with status {del_resp.status_code}"
    # End of test_get_tasks_skip_and_limit
