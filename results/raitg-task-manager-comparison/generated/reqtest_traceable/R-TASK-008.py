import uuid
import pytest
import requests

BASE_URL = "http://testserver"

@pytest.fixture
def create_task():
    """
    Create a task and return its JSON representation.
    """
    title = f"Test Task {uuid.uuid4()}"
    payload = {
        "title": title,
        "description": "A task created for testing GET /tasks/{task_id}.",
        "completed": False
    }
    response = requests.post(
        f"{BASE_URL}/tasks/",
        json=payload,
        timeout=20
    )
    # The specification documents a 201 response for a successful creation.
    assert response.status_code == 201, f"Expected 201 Created, got {response.status_code}"
    created = response.json()
    # The Task schema requires id, title, created_at; description and completed are optional.
    assert "id" in created, "Response missing 'id'"
    assert "title" in created, "Response missing 'title'"
    assert "created_at" in created, "Response missing 'created_at'"
    # Optional fields may be present; if present, they should be of correct type.
    if "description" in created:
        assert isinstance(created["description"], (str, type(None))), "description should be string or null"
    if "completed" in created:
        assert isinstance(created["completed"], bool), "completed should be boolean"
    if "updated_at" in created:
        assert isinstance(created["updated_at"], (str, type(None))), "updated_at should be string or null"
    return created

def test_get_task_returns_corresponding_task_object(create_task):
    """
    Test that GET /tasks/{task_id} returns the task object that was created.
    """
    task_id = create_task["id"]
    response = requests.get(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20
    )
    # The specification documents a 200 response for a successful read.
    assert response.status_code == 200, f"Expected 200 OK, got {response.status_code}"
    fetched = response.json()

    # The fetched task should contain the same id, title, description, completed, created_at, and updated_at.
    # These fields are part of the documented Task schema.
    assert fetched.get("id") == create_task.get("id"), "Fetched task id does not match created task id"
    assert fetched.get("title") == create_task.get("title"), "Fetched task title does not match created task title"
    assert fetched.get("description") == create_task.get("description"), "Fetched task description does not match created task description"
    assert fetched.get("completed") == create_task.get("completed"), "Fetched task completed status does not match created task status"
    assert fetched.get("created_at") == create_task.get("created_at"), "Fetched task created_at does not match created task created_at"
    assert fetched.get("updated_at") == create_task.get("updated_at"), "Fetched task updated_at does not match created task updated_at"

    # Ensure the fetched task contains all required keys from the Task schema.
    required_keys = {"id", "title", "created_at"}
    optional_keys = {"description", "completed", "updated_at"}
    fetched_keys = set(fetched.keys())
    assert required_keys.issubset(fetched_keys), f"Fetched task missing required keys: {required_keys - fetched_keys}"
    # No assertion on keys beyond the schema; they are not part of the documented behavior.
