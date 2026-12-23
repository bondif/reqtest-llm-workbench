import uuid
import requests
import pytest

BASE_URL = "http://testserver"

def create_task(title: str, completed: bool = False) -> dict:
    """Create a task and return the JSON response."""
    payload = {"title": title, "completed": completed}
    resp = requests.post(f"{BASE_URL}/tasks/", json=payload, timeout=20)
    resp.raise_for_status()
    assert resp.status_code == 201, f"Expected 201 Created, got {resp.status_code}"
    return resp.json()

def get_tasks(params: dict | None = None) -> requests.Response:
    """Retrieve tasks with optional query parameters."""
    return requests.get(f"{BASE_URL}/tasks/", params=params, timeout=20)

def test_filter_tasks_by_completed_status():
    # Create two distinct tasks: one completed, one not completed
    completed_task = create_task(f"completed_task_{uuid.uuid4()}", completed=True)
    incomplete_task = create_task(f"incomplete_task_{uuid.uuid4()}", completed=False)

    # 1. Verify that filtering by completed=true returns only the completed task
    resp_true = get_tasks(params={"completed": "true"})
    assert resp_true.status_code == 200, f"Expected 200 OK, got {resp_true.status_code}"
    tasks_true = resp_true.json()
    assert isinstance(tasks_true, list), "Response should be a list"
    assert len(tasks_true) == 1, f"Expected 1 task, got {len(tasks_true)}"
    assert tasks_true[0]["id"] == completed_task["id"], "Returned task does not match the completed task"

    # 2. Verify that filtering by completed=false returns only the incomplete task
    resp_false = get_tasks(params={"completed": "false"})
    assert resp_false.status_code == 200, f"Expected 200 OK, got {resp_false.status_code}"
    tasks_false = resp_false.json()
    assert isinstance(tasks_false, list), "Response should be a list"
    assert len(tasks_false) == 1, f"Expected 1 task, got {len(tasks_false)}"
    assert tasks_false[0]["id"] == incomplete_task["id"], "Returned task does not match the incomplete task"

    # 3. Verify that omitting the completed filter returns all tasks
    resp_all = get_tasks()
    assert resp_all.status_code == 200, f"Expected 200 OK, got {resp_all.status_code}"
    tasks_all = resp_all.json()
    assert isinstance(tasks_all, list), "Response should be a list"
    # The list may contain more tasks if the test environment is not isolated
    # We only assert that both created tasks are present
    ids = {task["id"] for task in tasks_all}
    assert completed_task["id"] in ids, "Completed task missing from unfiltered list"
    assert incomplete_task["id"] in ids, "Incomplete task missing from unfiltered list"

    # 4. Verify that providing an invalid value for completed results in a 422 Validation Error
    resp_invalid = get_tasks(params={"completed": "invalid"})
    assert resp_invalid.status_code == 422, f"Expected 422 Validation Error, got {resp_invalid.status_code}"
    error_detail = resp_invalid.json()
    assert "detail" in error_detail, "Error response should contain 'detail' field"

    # Note: The test does not assert behavior for other query parameters or pagination,
    # as those are not specified in the requirement.
