import uuid
import requests
import pytest

BASE_URL = "http://testserver"

def test_post_task_without_description():
    """
    The system shall accept POST /tasks/ payloads without a description field.
    """
    # Unique title to avoid accidental duplicates
    title = f"Test Task {uuid.uuid4()}"
    payload = {"title": title}

    response = requests.post(f"{BASE_URL}/tasks/", json=payload, timeout=20)

    # Expect a successful creation response (201 Created)
    assert response.status_code == 201, f"Expected 201 Created, got {response.status_code}"

    data = response.json()

    # Required fields in the response
    assert "title" in data, "Response missing 'title'"
    assert "id" in data, "Response missing 'id'"
    assert "created_at" in data, "Response missing 'created_at'"

    # Title should match the sent value
    assert data["title"] == title, f"Expected title '{title}', got '{data['title']}'"

    # Description is omitted in the request; it should be null in the response
    # (OpenAPI marks it as nullable)
    assert data.get("description") is None, (
        f"Expected description to be null, got {data.get('description')}"
    )

    # ID should be an integer
    assert isinstance(data["id"], int), f"Expected id to be int, got {type(data['id'])}"

    # created_at should be a string (date-time format)
    assert isinstance(data["created_at"], str), (
        f"Expected created_at to be str, got {type(data['created_at'])}"
    )
