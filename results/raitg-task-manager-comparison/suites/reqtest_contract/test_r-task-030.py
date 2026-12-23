import pytest
import requests

BASE_URL = "http://testserver"
TIMEOUT = 20  # seconds, to avoid hanging on stalled endpoints

@pytest.mark.timeout(TIMEOUT)
def test_task_id_assignment():
    """
    Test that the system assigns a unique integer id to each new task and ignores any client-supplied id.
    """
    client_id = 9999  # client-supplied id that should be ignored by the server

    # Payloads for two distinct tasks; the 'id' field is not defined in the OpenAPI spec for creation,
    # but we include it to verify that the server ignores it.
    payload1 = {"title": "Test Task 1", "id": client_id}
    payload2 = {"title": "Test Task 2", "id": client_id}

    # Create first task
    response1 = requests.post(
        f"{BASE_URL}/tasks/",
        json=payload1,
        timeout=TIMEOUT
    )
    assert response1.status_code == 201, f"Expected 201 Created, got {response1.status_code}"
    data1 = response1.json()
    assert "id" in data1, "Response JSON missing 'id' field"
    assert isinstance(data1["id"], int), f"Task id should be integer, got {type(data1['id'])}"
    assert data1["id"] != client_id, "Server did not ignore client-supplied id for first task"

    # Create second task
    response2 = requests.post(
        f"{BASE_URL}/tasks/",
        json=payload2,
        timeout=TIMEOUT
    )
    assert response2.status_code == 201, f"Expected 201 Created, got {response2.status_code}"
    data2 = response2.json()
    assert "id" in data2, "Response JSON missing 'id' field"
    assert isinstance(data2["id"], int), f"Task id should be integer, got {type(data2['id'])}"
    assert data2["id"] != client_id, "Server did not ignore client-supplied id for second task"

    # Verify that the two tasks have distinct ids, ensuring uniqueness
    assert data1["id"] != data2["id"], "Server assigned non-unique ids to distinct tasks"
