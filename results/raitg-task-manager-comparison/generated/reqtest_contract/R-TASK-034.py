import uuid
import requests
import pytest

BASE_URL = "http://testserver"

def test_task_ids_increasing():
    """
    Verify that each newly created task receives a strictly increasing integer ID.
    """
    created_ids = []

    # Create first task
    payload1 = {
        "title": f"test task {uuid.uuid4().hex}",
        "description": "first task"  # description is a nullable string; sending a string is acceptable
    }
    resp1 = requests.post(f"{BASE_URL}/tasks/", json=payload1, timeout=20)
    assert resp1.status_code == 201, f"Expected 201, got {resp1.status_code}"
    data1 = resp1.json()
    assert "id" in data1, "Response missing 'id'"
    id1 = data1["id"]
    assert isinstance(id1, int), f"id is not int: {id1}"
    created_ids.append(id1)

    # Create second task
    payload2 = {
        "title": f"test task {uuid.uuid4().hex}",
        "description": "second task"
    }
    resp2 = requests.post(f"{BASE_URL}/tasks/", json=payload2, timeout=20)
    assert resp2.status_code == 201, f"Expected 201, got {resp2.status_code}"
    data2 = resp2.json()
    assert "id" in data2, "Response missing 'id'"
    id2 = data2["id"]
    assert isinstance(id2, int), f"id is not int: {id2}"
    created_ids.append(id2)

    # Assert strictly increasing between first two tasks
    assert id2 > id1, f"Task IDs not strictly increasing: {id1} !< {id2}"

    # Create third task to further confirm monotonicity
    payload3 = {
        "title": f"test task {uuid.uuid4().hex}",
        "description": "third task"
    }
    resp3 = requests.post(f"{BASE_URL}/tasks/", json=payload3, timeout=20)
    assert resp3.status_code == 201, f"Expected 201, got {resp3.status_code}"
    data3 = resp3.json()
    assert "id" in data3, "Response missing 'id'"
    id3 = data3["id"]
    assert isinstance(id3, int), f"id is not int: {id3}"
    created_ids.append(id3)

    # Assert strictly increasing between second and third tasks
    assert id3 > id2, f"Task IDs not strictly increasing: {id2} !< {id3}"

    # Clean up: delete created tasks
    for task_id in created_ids:
        del_resp = requests.delete(f"{BASE_URL}/tasks/{task_id}", timeout=20)
        # Accept 204 (success) or 404 (already deleted) as valid cleanup responses
        assert del_resp.status_code in (204, 404), f"Failed to delete task {task_id}, status {del_resp.status_code}"
