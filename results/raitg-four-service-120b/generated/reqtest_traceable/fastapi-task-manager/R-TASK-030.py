import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def _post_task(payload):
    """
    Helper to POST a new task.
    The endpoint path is assumed to be /tasks based on the requirement context.
    """
    url = f"{BASE_URL}/tasks"
    response = requests.post(url, json=payload, timeout=TIMEOUT)
    # Accept any 2xx success code as documented (none provided, so we accept any 2xx)
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"
    return response.json()

def test_task_id_assignment():
    """
    Verify that the system assigns a unique integer id to each new task,
    ignoring any client‑supplied id in the request payload.
    """
    # First task with a client‑supplied id
    payload1 = {"id": 123, "name": "Task A"}
    resp1 = _post_task(payload1)
    assigned_id1 = resp1.get("id")
    assert isinstance(assigned_id1, int), "Assigned id is not an integer"
    assert assigned_id1 != payload1["id"], "Client‑supplied id was not ignored for first task"

    # Second task with a different client‑supplied id
    payload2 = {"id": 456, "name": "Task B"}
    resp2 = _post_task(payload2)
    assigned_id2 = resp2.get("id")
    assert isinstance(assigned_id2, int), "Assigned id is not an integer"
    assert assigned_id2 != payload2["id"], "Client‑supplied id was not ignored for second task"

    # Ensure uniqueness across tasks
    assert assigned_id1 != assigned_id2, "Assigned ids are not unique across tasks"

    # Uncertainty: the exact request payload schema and response fields are not documented;
    # this test assumes the presence of an 'id' field in the JSON response.
