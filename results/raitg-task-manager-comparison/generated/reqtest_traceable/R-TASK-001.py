import uuid
import pytest
import requests

BASE_URL = "http://testserver"

def test_create_task_success():
    """
    Test that a valid TaskCreate payload results in HTTP 201 and a task body
    containing the expected fields.
    """
    title = f"Test Task {uuid.uuid4()}"
    payload = {"title": title}

    response = requests.post(f"{BASE_URL}/tasks/", json=payload, timeout=20)

    assert response.status_code == 201, f"Expected status 201, got {response.status_code}"
    data = response.json()

    # Required fields
    assert "id" in data, "Response missing required field 'id'"
    assert isinstance(data["id"], int), f"'id' should be int, got {type(data['id'])}"
    assert "title" in data, "Response missing required field 'title'"
    assert data["title"] == title, f"Title mismatch: expected {title}, got {data['title']}"
    assert "created_at" in data, "Response missing required field 'created_at'"
    assert isinstance(data["created_at"], str), f"'created_at' should be string, got {type(data['created_at'])}"

    # Optional fields
    assert "completed" in data, "Response missing optional field 'completed'"
    assert data["completed"] is False, f"Default 'completed' should be False, got {data['completed']}"
    assert "updated_at" in data, "Response missing optional field 'updated_at'"
    if data["updated_at"] is not None:
        assert isinstance(data["updated_at"], str), f"'updated_at' should be string or null, got {type(data['updated_at'])}"


def test_create_task_with_completed_flag():
    """
    Test that providing the 'completed' flag in the payload is reflected in the response.
    """
    title = f"Test Task {uuid.uuid4()}"
    payload = {"title": title, "completed": True}

    response = requests.post(f"{BASE_URL}/tasks/", json=payload, timeout=20)

    assert response.status_code == 201, f"Expected status 201, got {response.status_code}"
    data = response.json()

    assert "completed" in data, "Response missing 'completed' field"
    assert data["completed"] is True, f"'completed' should be True, got {data['completed']}"
    assert data["title"] == title, f"Title mismatch: expected {title}, got {data['title']}"
    assert "id" in data, "Response missing 'id' field"
    assert isinstance(data["id"], int), f"'id' should be int, got {type(data['id'])}"
    assert "created_at" in data, "Response missing 'created_at' field"
    assert isinstance(data["created_at"], str), f"'created_at' should be string, got {type(data['created_at'])}"
    # updated_at may be null or string
    if data["updated_at"] is not None:
        assert isinstance(data["updated_at"], str), f"'updated_at' should be string or null, got {type(data['updated_at'])}"
