import uuid
import pytest
import requests

BASE_URL = "http://testserver"

@pytest.fixture(scope="module")
def created_task():
    """
    Create a task via the API and return its ID and payload.
    """
    title = f"Test Task {uuid.uuid4()}"
    payload = {
        "title": title,
        "description": "This is a test task created for table existence verification.",
        "completed": False
    }
    response = requests.post(
        f"{BASE_URL}/tasks/",
        json=payload,
        timeout=20
    )
    # The service must return 201 Created on successful task creation.
    assert response.status_code == 201, f"Expected 201 Created, got {response.status_code}"
    data = response.json()
    # The response must include an integer ID, the title, description, and completed status.
    assert isinstance(data.get("id"), int), "Task ID should be an integer"
    assert data.get("title") == title, "Returned title does not match"
    assert data.get("description") == payload["description"], "Returned description does not match"
    assert data.get("completed") is False, "Returned completed status should be False"
    # The created_at field must be present and a string.
    assert isinstance(data.get("created_at"), str), "created_at should be a string"
    # updated_at may be null or a string; we accept either.
    assert data.get("updated_at") is None or isinstance(data.get("updated_at"), str), "updated_at should be null or a string"
    return data["id"], payload

def test_create_task_success(created_task):
    """
    Verify that a task can be created successfully, implying the tasks table exists.
    """
    task_id, payload = created_task
    # The fixture already performed assertions; this test ensures the fixture succeeded.
    assert task_id is not None, "Task ID should not be None"

def test_get_task_by_id(created_task):
    """
    Verify that a created task can be retrieved by its ID.
    """
    task_id, payload = created_task
    response = requests.get(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20
    )
    # The service must return 200 OK for a valid task ID.
    assert response.status_code == 200, f"Expected 200 OK, got {response.status_code}"
    data = response.json()
    # The retrieved task must match the created task.
    assert data.get("id") == task_id, "Retrieved task ID does not match"
    assert data.get("title") == payload["title"], "Retrieved title does not match"
    assert data.get("description") == payload["description"], "Retrieved description does not match"
    assert data.get("completed") is False, "Retrieved completed status should be False"
    assert isinstance(data.get("created_at"), str), "created_at should be a string"
    assert data.get("updated_at") is None or isinstance(data.get("updated_at"), str), "updated_at should be null or a string"
"""
Note:
- The tests rely on the presence of the /tasks/ endpoint and its ability to create and retrieve tasks.
- If the tasks table is not created at startup, the POST request will likely fail with a 500 Internal Server Error,
  causing the tests to fail as expected.
- The tests use a unique title generated with uuid4 to avoid collisions with existing data.
"""
