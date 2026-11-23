import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def create_task(payload):
    """
    Helper to POST a new task to the service.
    Returns the JSON response if the request succeeded with a 2xx status code.
    """
    response = requests.post(f"{BASE_URL}/tasks", json=payload, timeout=TIMEOUT)
    # Accept any documented success code (any 2xx). Since we have no spec, we accept any 2xx.
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"
    return response.json()


def test_task_ids_are_strictly_increasing():
    """
    The system shall assign strictly increasing integer ids to newly created tasks.
    """
    # Create first task
    task1 = create_task({"title": "Task 1"})
    assert "id" in task1, "Response JSON must contain 'id' field"
    id1 = task1["id"]
    assert isinstance(id1, int), f"Task id should be integer, got {type(id1)}"
    # Create second task
    task2 = create_task({"title": "Task 2"})
    assert "id" in task2, "Response JSON must contain 'id' field"
    id2 = task2["id"]
    assert isinstance(id2, int), f"Task id should be integer, got {type(id2)}"
    # Verify strictly increasing order
    assert id2 > id1, f"Second task id ({id2}) is not greater than first task id ({id1})"

    # Note: If the service reuses ids after deletions or has non‑sequential gaps,
    # the requirement only mandates strict increase for successive creations,
    # which this test validates. No further assumptions are made.
