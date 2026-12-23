import pytest
import requests

BASE_URL = "http://testserver"
TIMEOUT = 20  # seconds per request

def test_delete_task_idempotent_behavior():
    """
    Verify that a subsequent DELETE request for the same task_id returns HTTP 404.
    """
    # Retrieve existing tasks to obtain a valid task_id
    resp = requests.get(f"{BASE_URL}/tasks/", timeout=TIMEOUT)
    assert resp.status_code == 200, f"GET /tasks failed with status {resp.status_code}"
    tasks = resp.json()
    if not tasks:
        pytest.skip("No tasks available to test DELETE behavior.")

    task_id = tasks[0]["id"]

    # First DELETE should succeed with 204 No Content
    del_resp1 = requests.delete(f"{BASE_URL}/tasks/{task_id}", timeout=TIMEOUT)
    assert del_resp1.status_code == 204, (
        f"First DELETE returned {del_resp1.status_code}, expected 204 No Content"
    )

    # Second DELETE on the same task_id should return 404 Not Found
    del_resp2 = requests.delete(f"{BASE_URL}/tasks/{task_id}", timeout=TIMEOUT)
    assert del_resp2.status_code == 404, (
        f"Second DELETE returned {del_resp2.status_code}, expected 404 Not Found"
    )
