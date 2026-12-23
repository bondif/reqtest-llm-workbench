import uuid

import pytest
import requests

BASE_URL = "http://testserver"


def test_update_task_sets_completed_true():
    """
    Test that updating a task with {"completed": true} sets the completed flag to true.
    """
    # Create a new task with a unique title
    unique_title = f"test-task-{uuid.uuid4()}"
    create_payload = {"title": unique_title}
    create_resp = requests.post(
        f"{BASE_URL}/tasks/",
        json=create_payload,
        timeout=20,
    )
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
    create_data = create_resp.json()
    task_id = create_data["id"]

    # Update the task to set completed=true
    update_payload = {"completed": True}
    update_resp = requests.put(
        f"{BASE_URL}/tasks/{task_id}",
        json=update_payload,
        timeout=20,
    )
    assert update_resp.status_code == 200, f"Expected 200 OK, got {update_resp.status_code}"
    update_data = update_resp.json()
    # The spec defines completed as a boolean; assert it is true
    assert update_data.get("completed") is True, "Updated task should have completed=true"

    # Retrieve the task to confirm the completed flag persisted
    get_resp = requests.get(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20,
    )
    assert get_resp.status_code == 200, f"Expected 200 OK, got {get_resp.status_code}"
    get_data = get_resp.json()
    assert get_data.get("completed") is True, "Fetched task should have completed=true"
    # Ensure the task ID matches the one we created
    assert get_data.get("id") == task_id, "Fetched task ID should match the created task ID"
    # Ensure the title remains unchanged
    assert get_data.get("title") == unique_title, "Fetched task title should match the created title"
