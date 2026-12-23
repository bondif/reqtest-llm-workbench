import uuid
import pytest
import requests

BASE_URL = "http://testserver"
TIMEOUT = 20  # seconds


@pytest.fixture
def create_task():
    """
    Create a new task and return its ID and the original payload.
    """
    title = f"Test Task {uuid.uuid4()}"
    description = f"Description {uuid.uuid4()}"
    payload = {"title": title, "description": description, "completed": False}
    response = requests.post(
        f"{BASE_URL}/tasks/",
        json=payload,
        timeout=TIMEOUT,
    )
    assert response.status_code == 201, f"Task creation failed: {response.text}"
    task = response.json()
    # Ensure the returned task contains the expected fields
    assert task["title"] == title
    assert task["description"] == description
    assert task["completed"] is False
    assert "id" in task
    assert "created_at" in task
    # updated_at may be null on creation
    assert "updated_at" in task
    return task["id"], task


def test_update_task_returns_updated_object(create_task):
    """
    The system shall update mutable fields of the task and return the updated object
    when PUT /tasks/{task_id} is called with a valid body.
    """
    task_id, original_task = create_task

    # Prepare updated data
    updated_title = f"Updated Title {uuid.uuid4()}"
    updated_description = f"Updated Description {uuid.uuid4()}"
    updated_completed = True
    update_payload = {
        "title": updated_title,
        "description": updated_description,
        "completed": updated_completed,
    }

    # Perform the update
    update_response = requests.put(
        f"{BASE_URL}/tasks/{task_id}",
        json=update_payload,
        timeout=TIMEOUT,
    )
    assert update_response.status_code == 200, f"Update failed: {update_response.text}"
    updated_task = update_response.json()

    # Assert that the returned object contains the updated fields
    assert updated_task["id"] == task_id, "Task ID should remain unchanged"
    assert updated_task["title"] == updated_title, "Title should be updated"
    assert updated_task["description"] == updated_description, "Description should be updated"
    assert updated_task["completed"] is updated_completed, "Completed flag should be updated"

    # The schema includes created_at and updated_at; they should be present
    assert "created_at" in updated_task, "created_at should be present in the response"
    assert "updated_at" in updated_task, "updated_at should be present in the response"

    # The updated_at field should not be null after an update (implementation dependent)
    # If the service returns null, this assertion may fail; adjust if necessary.
    assert updated_task["updated_at"] is not None, "updated_at should not be null after update"

    # Ensure that other immutable fields remain unchanged
    assert updated_task["created_at"] == original_task["created_at"], "created_at should not change"

    # The response should not contain any unexpected fields
    # (Only fields defined in the Task schema are expected)
    expected_keys = {"id", "title", "description", "completed", "created_at", "updated_at"}
    assert set(updated_task.keys()) == expected_keys, "Response contains unexpected fields"
