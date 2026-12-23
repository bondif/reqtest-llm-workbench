import uuid
import requests
import pytest

BASE_URL = "http://testserver"

def test_get_task_returns_corresponding_task_object():
    """
    Test that a GET request to /tasks/{task_id} returns the task object that was created.
    """
    # Create a unique task
    unique_title = f"Test Task {uuid.uuid4()}"
    create_payload = {"title": unique_title}
    create_resp = requests.post(
        f"{BASE_URL}/tasks/",
        json=create_payload,
        timeout=20,
    )
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
    created_task = create_resp.json()

    # Verify the created task contains required fields
    assert isinstance(created_task, dict), "Created task response is not a JSON object"
    for field in ("title", "id", "created_at"):
        assert field in created_task, f"Missing required field '{field}' in created task"

    task_id = created_task["id"]
    assert isinstance(task_id, int), f"Task ID should be an integer, got {type(task_id)}"

    # Retrieve the task by ID
    get_resp = requests.get(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20,
    )
    assert get_resp.status_code == 200, f"Expected 200 OK, got {get_resp.status_code}"
    fetched_task = get_resp.json()

    # Verify the fetched task matches the created task
    assert isinstance(fetched_task, dict), "Fetched task response is not a JSON object"
    for field in ("title", "id", "created_at"):
        assert field in fetched_task, f"Missing required field '{field}' in fetched task"

    assert fetched_task["id"] == task_id, "Fetched task ID does not match requested ID"
    assert fetched_task["title"] == unique_title, "Fetched task title does not match created title"
    assert isinstance(fetched_task["created_at"], str), "created_at should be a string"

    # Optional fields may be present; if present, they should be of the correct type
    if "description" in fetched_task:
        # description can be string or null; no further type check needed
        pass
    if "completed" in fetched_task:
        assert isinstance(fetched_task["completed"], bool), "completed should be a boolean"
    if "updated_at" in fetched_task:
        # updated_at can be string or null; no further type check needed
        pass
    # End of test
