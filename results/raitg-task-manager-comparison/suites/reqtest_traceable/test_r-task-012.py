import uuid
import pytest
import requests

BASE_URL = "http://testserver"
TIMEOUT = 20  # seconds


def create_task(title: str, description: str, completed: bool):
    """Helper to create a task and return its ID and data."""
    payload = {"title": title, "description": description, "completed": completed}
    response = requests.post(f"{BASE_URL}/tasks/", json=payload, timeout=TIMEOUT)
    assert response.status_code == 201, f"Expected 201 Created, got {response.status_code}"
    data = response.json()
    assert "id" in data, "Response missing 'id'"
    return data["id"], data


def get_task(task_id: int):
    """Helper to retrieve a task by ID."""
    response = requests.get(f"{BASE_URL}/tasks/{task_id}", timeout=TIMEOUT)
    assert response.status_code == 200, f"Expected 200 OK, got {response.status_code}"
    return response.json()


def test_partial_put_updates_only_specified_fields():
    """
    Test that a partial payload on PUT /tasks/{task_id} updates only the provided fields
    and leaves omitted fields unchanged.
    """
    # Unique test data
    unique_suffix = str(uuid.uuid4())
    original_title = f"Original Title {unique_suffix}"
    original_description = f"Original description {unique_suffix}"
    original_completed = False

    # Create a task
    task_id, created_task = create_task(original_title, original_description, original_completed)

    # Retrieve the task to capture its initial state
    before_update = get_task(task_id)
    before_description = before_update["description"]
    before_completed = before_update["completed"]
    before_updated_at = before_update.get("updated_at")

    # Prepare a partial update: only change the title
    new_title = f"Updated Title {unique_suffix}"
    partial_payload = {"title": new_title}

    # Perform the partial update
    put_response = requests.put(
        f"{BASE_URL}/tasks/{task_id}",
        json=partial_payload,
        timeout=TIMEOUT,
    )
    assert put_response.status_code == 200, f"Expected 200 OK, got {put_response.status_code}"
    updated_task = put_response.json()

    # Assertions for the updated task
    assert updated_task["id"] == task_id, "Task ID should remain unchanged"
    assert updated_task["title"] == new_title, "Title should be updated to the new value"
    # Omitted fields should remain unchanged
    assert updated_task["description"] == before_description, (
        "Description should remain unchanged after partial update"
    )
    assert updated_task["completed"] == before_completed, (
        "Completed status should remain unchanged after partial update"
    )
    # The updated_at field should be present and not null
    assert "updated_at" in updated_task, "Response should include 'updated_at'"
    assert updated_task["updated_at"] is not None, "'updated_at' should not be null after update"
    # If the original updated_at was not null, it should change
    if before_updated_at is not None:
        assert updated_task["updated_at"] != before_updated_at, (
            "updated_at should change after the task is updated"
        )
    # Ensure the created_at timestamp remains unchanged
    assert updated_task["created_at"] == before_update["created_at"], (
        "created_at should remain unchanged after update"
    )
    # Ensure the response contains all required fields
    for field in ("id", "title", "description", "completed", "created_at", "updated_at"):
        assert field in updated_task, f"Response missing required field '{field}'"

    # Optional: Verify that the task in the system reflects the changes
    final_task = get_task(task_id)
    assert final_task["title"] == new_title, "Final task title should match updated title"
    assert final_task["description"] == before_description, (
        "Final task description should remain unchanged"
    )
    assert final_task["completed"] == before_completed, (
        "Final task completed status should remain unchanged"
    )
    assert final_task["created_at"] == before_update["created_at"], (
        "Final task created_at should remain unchanged"
    )
    assert final_task["updated_at"] == updated_task["updated_at"], (
        "Final task updated_at should match the value returned by PUT"
    )
    # If the system supports deletion, clean up (optional)
    # requests.delete(f"{BASE_URL}/tasks/{task_id}", timeout=TIMEOUT)
    # Note: Deletion is not required for this test but can be added if desired
    # End of test
    return
