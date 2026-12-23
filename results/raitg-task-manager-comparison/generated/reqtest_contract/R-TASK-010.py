import uuid
import requests
import pytest

BASE_URL = "http://testserver"

# The test verifies that a PUT request to /tasks/{task_id} updates the mutable fields
# (title, description, completed) and returns the updated task object with the
# required fields.  It uses a unique title to avoid accidental collisions with
# existing tasks.  The test does not rely on any authentication credentials
# because none are provided in the specification.

def test_update_task_returns_updated_object():
    # Create a new task to update
    create_payload = {
        "title": f"Test Task {uuid.uuid4()}",
        "description": "Initial description",
        "completed": False
    }
    create_resp = requests.post(
        f"{BASE_URL}/tasks/",
        json=create_payload,
        headers={"Content-Type": "application/json"},
        timeout=20
    )
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
    created_task = create_resp.json()
    # Required fields must be present in the created task
    assert "id" in created_task, "Created task missing 'id'"
    assert "title" in created_task, "Created task missing 'title'"
    assert "created_at" in created_task, "Created task missing 'created_at'"

    task_id = created_task["id"]

    # Prepare updated fields
    updated_payload = {
        "title": f"Updated Task {uuid.uuid4()}",
        "description": "Updated description",
        "completed": True
    }
    # Send PUT request to update the task
    update_resp = requests.put(
        f"{BASE_URL}/tasks/{task_id}",
        json=updated_payload,
        headers={"Content-Type": "application/json"},
        timeout=20
    )
    # The specification defines a 200 OK response for a successful update
    assert update_resp.status_code == 200, f"Expected 200 OK, got {update_resp.status_code}"
    updated_task = update_resp.json()

    # Verify that the returned object contains the required fields
    assert "id" in updated_task, "Updated task missing 'id'"
    assert "title" in updated_task, "Updated task missing 'title'"
    assert "created_at" in updated_task, "Updated task missing 'created_at'"

    # The updated_at field is nullable; it should be present but may be null
    assert "updated_at" in updated_task, "Updated task missing 'updated_at'"

    # Verify that the mutable fields were updated correctly
    assert updated_task["id"] == task_id, "Task ID changed after update"
    assert updated_task["title"] == updated_payload["title"], "Title was not updated"
    assert updated_task["description"] == updated_payload["description"], "Description was not updated"
    assert updated_task["completed"] == updated_payload["completed"], "Completed flag was not updated"

    # Optional: confirm that the updated_at timestamp is later than created_at
    # (only if both are non-null).  This is not required by the spec but provides
    # additional confidence that the update was persisted.
    if updated_task["updated_at"] and updated_task["created_at"]:
        assert updated_task["updated_at"] > updated_task["created_at"], (
            "updated_at is not later than created_at"
        )
