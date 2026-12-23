import uuid
import pytest
import requests

BASE_URL = "http://testserver"
TIMEOUT = 20  # seconds


def test_put_partial_payload_updates_only_specified_fields():
    """
    Test that a partial payload on PUT /tasks/{task_id} updates only the provided fields
    and leaves omitted fields unchanged.
    """
    # Create a unique task
    original_title = f"Test Task {uuid.uuid4()}"
    payload_create = {
        "title": original_title,
        "description": "Initial description",
        "completed": False,
    }
    resp_create = requests.post(
        f"{BASE_URL}/tasks/",
        json=payload_create,
        headers={"Content-Type": "application/json"},
        timeout=TIMEOUT,
    )
    assert resp_create.status_code == 201, f"Expected 201 Created, got {resp_create.status_code}"
    task = resp_create.json()
    task_id = task["id"]
    created_at = task["created_at"]
    original_description = task["description"]
    original_completed = task["completed"]

    # Prepare a partial update: only change the title
    new_title = f"Updated Title {uuid.uuid4()}"
    payload_update = {"title": new_title}
    resp_update = requests.put(
        f"{BASE_URL}/tasks/{task_id}",
        json=payload_update,
        headers={"Content-Type": "application/json"},
        timeout=TIMEOUT,
    )
    assert resp_update.status_code == 200, f"Expected 200 OK, got {resp_update.status_code}"
    updated_task = resp_update.json()

    # Assert that the title was updated
    assert updated_task["title"] == new_title, "Title was not updated correctly"

    # Assert that omitted fields remain unchanged
    assert updated_task["description"] == original_description, (
        "Description should remain unchanged when omitted in update"
    )
    assert updated_task["completed"] == original_completed, (
        "Completed flag should remain unchanged when omitted in update"
    )

    # Assert that immutable fields are unchanged
    assert updated_task["id"] == task_id, "Task ID should not change"
    assert updated_task["created_at"] == created_at, "Created timestamp should not change"

    # The updated_at field is optional and may be null; no assertion on its value is required.
