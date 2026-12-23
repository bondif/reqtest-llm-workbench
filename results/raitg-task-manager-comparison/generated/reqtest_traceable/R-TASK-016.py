import uuid
import requests
import pytest

BASE_URL = "http://testserver"

def test_create_task_defaults_completed_to_false():
    """
    The system shall default the completed field to false when POST /tasks/ omits it.
    """
    # Unique title to avoid clashes with existing tasks
    title = f"Test Task {uuid.uuid4()}"
    payload = {"title": title}  # 'completed' omitted intentionally

    response = requests.post(f"{BASE_URL}/tasks/", json=payload, timeout=20)

    # The specification documents a 201 response for a successful creation
    assert response.status_code == 201, f"Expected status code 201, got {response.status_code}"

    data = response.json()

    # The response schema requires a 'completed' field; it should default to False
    assert "completed" in data, "Response JSON missing 'completed' field"
    assert data["completed"] is False, f"Expected 'completed' to be False, got {data['completed']}"

    # Optional: verify that the returned task contains the title we sent
    assert data.get("title") == title, f"Expected title '{title}', got '{data.get('title')}'"
