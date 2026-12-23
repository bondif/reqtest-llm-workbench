import pytest
import requests

BASE_URL = "http://testserver"

def test_task_description_length_1000():
    """
    The system shall accept task descriptions up to at least 1000 characters.
    This test verifies that a description of exactly 1000 characters is accepted
    and returned unchanged by the API.
    """
    description = "a" * 1000
    payload = {"title": "Test Task", "description": description}

    response = requests.post(
        f"{BASE_URL}/tasks/",
        json=payload,
        timeout=20,
    )

    # The API should respond with a 201 Created status for a successful creation.
    assert response.status_code == 201, f"Expected 201 Created, got {response.status_code}"

    data = response.json()

    # The returned task must contain the same description.
    assert data.get("description") == description, "Description was altered or truncated"

    # Required fields from the Task schema should be present.
    assert "id" in data, "Missing 'id' in response"
    assert "created_at" in data, "Missing 'created_at' in response"

    # The 'completed' field should default to False if not provided.
    assert data.get("completed") is False, "Default 'completed' value is not False"

    # The 'title' should match the input.
    assert data.get("title") == payload["title"], "Title mismatch"

    # The description length should be exactly 1000 characters.
    assert len(data.get("description", "")) == 1000, "Description length mismatch"

# Note: The OpenAPI spec limits description to 500 characters, which conflicts with
# the requirement. This test will fail against a service that enforces the spec
# but will pass against a service that correctly implements the requirement.
