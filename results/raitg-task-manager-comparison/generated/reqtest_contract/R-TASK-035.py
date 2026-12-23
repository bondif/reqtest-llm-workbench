import uuid
import requests
import pytest

BASE_URL = "http://testserver"
TIMEOUT = 20  # seconds


def test_tasks_empty_after_deletion():
    """
    Verify that after all tasks have been deleted, GET /tasks/ returns an empty list.
    """
    # Step 1: Retrieve current tasks
    resp = requests.get(f"{BASE_URL}/tasks/", timeout=TIMEOUT)
    assert resp.status_code == 200, f"GET /tasks/ failed with status {resp.status_code}"
    try:
        tasks = resp.json()
    except ValueError:
        pytest.fail("GET /tasks/ did not return valid JSON")
    assert isinstance(tasks, list), f"GET /tasks/ returned non-list: {tasks}"

    # Step 2: Delete all existing tasks
    for task in tasks:
        task_id = task.get("id")
        if task_id is None:
            pytest.fail(f"Task missing 'id' field: {task}")
        del_resp = requests.delete(f"{BASE_URL}/tasks/{task_id}", timeout=TIMEOUT)
        assert del_resp.status_code == 204, f"DELETE /tasks/{task_id} failed with status {del_resp.status_code}"

    # Step 3: Create a new task to ensure create/delete work
    new_title = f"test-task-{uuid.uuid4()}"
    create_payload = {"title": new_title}
    create_resp = requests.post(f"{BASE_URL}/tasks/", json=create_payload, timeout=TIMEOUT)
    assert create_resp.status_code == 201, f"POST /tasks/ failed with status {create_resp.status_code}"
    try:
        created_task = create_resp.json()
    except ValueError:
        pytest.fail("POST /tasks/ did not return valid JSON")
    created_id = created_task.get("id")
    assert created_id is not None, "Created task missing 'id' field"

    # Step 4: Delete the newly created task
    del_resp = requests.delete(f"{BASE_URL}/tasks/{created_id}", timeout=TIMEOUT)
    assert del_resp.status_code == 204, f"DELETE /tasks/{created_id} failed with status {del_resp.status_code}"

    # Step 5: Verify that GET /tasks/ returns an empty list
    final_resp = requests.get(f"{BASE_URL}/tasks/", timeout=TIMEOUT)
    assert final_resp.status_code == 200, f"GET /tasks/ after deletion failed with status {final_resp.status_code}"
    try:
        final_tasks = final_resp.json()
    except ValueError:
        pytest.fail("GET /tasks/ after deletion did not return valid JSON")
    assert isinstance(final_tasks, list), f"GET /tasks/ after deletion returned non-list: {final_tasks}"
    assert final_tasks == [], f"Expected empty list after deletion, got: {final_tasks}"
    assert len(final_tasks) == 0, f"Expected 0 tasks after deletion, got {len(final_tasks)}"
