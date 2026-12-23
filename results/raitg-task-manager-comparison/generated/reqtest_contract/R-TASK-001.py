import datetime

import pytest
import requests

BASE_URL = "http://testserver"


def test_create_task_returns_201_and_task_body():
    unique_title = f"Test Task {datetime.datetime.utcnow().isoformat()}"
    payload = {
        "title": unique_title,
        "description": "A test task",
        "completed": False,
    }

    response = requests.post(f"{BASE_URL}/tasks/", json=payload, timeout=20)

    assert response.status_code == 201, f"Expected 201, got {response.status_code}"
    data = response.json()

    # Required fields
    assert "title" in data, "Response missing 'title'"
    assert "id" in data, "Response missing 'id'"
    assert "created_at" in data, "Response missing 'created_at'"

    # Validate values
    assert data["title"] == unique_title, "Title mismatch"
    assert isinstance(data["id"], int), "ID is not an integer"
    assert isinstance(data["created_at"], str), "created_at is not a string"

    # Optional fields
    if "description" in data:
        assert data["description"] in (None, "A test task"), "Description mismatch"

    if "completed" in data:
        assert data["completed"] is False, "Completed flag mismatch"
