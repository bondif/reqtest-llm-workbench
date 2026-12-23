import uuid
import requests
import pytest

BASE_URL = "http://testserver"

def _create_task(title: str) -> int:
    """Create a task and return its integer ID."""
    payload = {"title": title}
    response = requests.post(f"{BASE_URL}/tasks/", json=payload, timeout=20)
    assert response.status_code == 201, f"Expected 201 Created, got {response.status_code}"
    data = response.json()
    assert "id" in data, "Response JSON missing 'id' field"
    assert isinstance(data["id"], int), f"Task ID is not an integer: {data['id']}"
    return data["id"]

def test_task_ids_are_strictly_increasing():
    """
    The system shall assign strictly increasing integer ids to newly created tasks.
    """
    # Create three tasks with unique titles to avoid accidental duplicates.
    id1 = _create_task(f"Task {uuid.uuid4()}")
    id2 = _create_task(f"Task {uuid.uuid4()}")
    id3 = _create_task(f"Task {uuid.uuid4()}")

    # Assert that each subsequent ID is greater than the previous one.
    assert id2 > id1, f"Task ID {id2} is not greater than previous ID {id1}"
    assert id3 > id2, f"Task ID {id3} is not greater than previous ID {id2}"
    # The above assertions implicitly confirm that IDs are unique and strictly increasing.
