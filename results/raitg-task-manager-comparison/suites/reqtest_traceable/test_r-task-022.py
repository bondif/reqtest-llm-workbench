import uuid
import pytest
import requests

BASE_URL = "http://testserver"

@pytest.fixture
def create_task():
    """Create a task and return its ID and original data."""
    task_data = {
        "title": f"Test Task {uuid.uuid4()}",
        "description": "Initial description",
        "completed": False
    }
    resp = requests.post(
        f"{BASE_URL}/tasks/",
        json=task_data,
        timeout=20
    )
    assert resp.status_code == 201, f"Task creation failed: {resp.status_code}"
    created = resp.json()
    # Ensure the returned task contains the expected fields
    assert created["title"] == task_data["title"]
    assert created["description"] == task_data["description"]
    assert created["completed"] == task_data["completed"]
    assert "id" in created
    return created["id"], task_data

def test_put_persistence(create_task):
    task_id, original_data = create_task

    # Update only the title
    new_title = f"Updated Title {uuid.uuid4()}"
    update_payload = {"title": new_title}
    put_resp = requests.put(
        f"{BASE_URL}/tasks/{task_id}",
        json=update_payload,
        timeout=20
    )
    # The spec defines a 200 response for a successful update
    assert put_resp.status_code == 200, f"PUT failed: {put_resp.status_code}"
    updated_task = put_resp.json()
    # The returned task should reflect the updated title
    assert updated_task["title"] == new_title
    # The description should remain unchanged
    assert updated_task["description"] == original_data["description"]
    # The completed flag should remain unchanged
    assert updated_task["completed"] == original_data["completed"]

    # Retrieve the task again to confirm persistence
    get_resp = requests.get(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20
    )
    assert get_resp.status_code == 200, f"GET after PUT failed: {get_resp.status_code}"
    retrieved_task = get_resp.json()
    # The retrieved task must match the updated data
    assert retrieved_task["title"] == new_title
    assert retrieved_task["description"] == original_data["description"]
    assert retrieved_task["completed"] == original_data["completed"]
    # The ID should remain the same
    assert retrieved_task["id"] == task_id

    # Update the completed flag
    update_payload = {"completed": True}
    put_resp = requests.put(
        f"{BASE_URL}/tasks/{task_id}",
        json=update_payload,
        timeout=20
    )
    assert put_resp.status_code == 200, f"PUT completed flag failed: {put_resp.status_code}"
    updated_task = put_resp.json()
    assert updated_task["completed"] is True

    # Final GET to confirm the completed flag persisted
    get_resp = requests.get(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20
    )
    assert get_resp.status_code == 200, f"Final GET failed: {get_resp.status_code}"
    final_task = get_resp.json()
    assert final_task["completed"] is True
    # The title should still be the previously updated title
    assert final_task["title"] == new_title
    # The description should still be the original description
    assert final_task["description"] == original_data["description"]
    # The ID should remain unchanged
    assert final_task["id"] == task_id
