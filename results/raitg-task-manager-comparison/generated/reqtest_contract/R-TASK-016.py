import uuid
import pytest
import requests

BASE_URL = "http://testserver"
TIMEOUT = 20  # seconds


def test_create_task_defaults_completed_false():
    """
    Test that POST /tasks/ without the 'completed' field defaults it to False.
    """
    # Unique title to avoid clashes with existing tasks
    unique_title = f"Test Task {uuid.uuid4()}"

    # Payload with only the required 'title' field
    payload = {"title": unique_title}

    # Create the task
    create_resp = requests.post(
        f"{BASE_URL}/tasks/",
        json=payload,
        timeout=TIMEOUT,
    )
    # The spec defines a 201 response for a successful creation
    assert create_resp.status_code == 201, f"Expected 201, got {create_resp.status_code}"

    # Parse the JSON response
    try:
        task = create_resp.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    # The response must contain the fields defined in the spec
    required_fields = {"title", "id", "created_at"}
    assert required_fields.issubset(task.keys()), f"Missing required fields: {required_fields - task.keys()}"

    # Verify that the title matches what we sent
    assert task["title"] == unique_title, "Title in response does not match request"

    # Verify that the 'completed' field is present and defaults to False
    assert "completed" in task, "'completed' field missing in response"
    assert task["completed"] is False, f"Expected 'completed' to default to False, got {task['completed']}"

    # Optional: Verify that 'id' is an integer and 'created_at' is a string
    assert isinstance(task["id"], int), f"'id' should be int, got {type(task['id'])}"
    assert isinstance(task["created_at"], str), f"'created_at' should be str, got {type(task['created_at'])}"
    # Note: The format of 'created_at' is a date-time string; we don't validate the format here
    # because the spec only guarantees it is a string.
