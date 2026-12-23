import pytest
import requests

BASE_URL = "http://testserver"

def test_create_task_without_description():
    """
    The system shall accept POST /tasks/ payloads without a description field.
    """
    payload = {"title": "Unique Task Title 12345"}
    response = requests.post(f"{BASE_URL}/tasks/", json=payload, timeout=20)

    # Expect a successful creation response (201 Created)
    assert response.status_code == 201, f"Expected 201 Created, got {response.status_code}"

    data = response.json()

    # The response should include a 'description' field that is null
    assert "description" in data, "Response missing 'description' field"
    assert data["description"] is None, f"Expected description to be null, got {data['description']}"

    # The title should be echoed back correctly
    assert data["title"] == payload["title"], "Title mismatch in response"

    # The response should include an 'id' field indicating the created task
    assert "id" in data, "Response missing 'id' field"
    assert isinstance(data["id"], int), f"Expected 'id' to be an integer, got {type(data['id'])}"
