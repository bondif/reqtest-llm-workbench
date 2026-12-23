import uuid
import requests
import pytest

BASE_URL = "http://testserver"

def test_create_task_accepts_description_of_length_1000():
    """
    Test that the system accepts a task description of at least 1000 characters.
    The test creates a task with a 1000-character description and verifies that
    the response status code is 201 and that the returned description matches
    the sent value exactly (i.e., no truncation occurs).
    """
    # Generate a unique title to avoid collisions with existing tasks
    unique_title = f"Test Task {uuid.uuid4()}"
    # Create a description string of exactly 1000 characters
    description = "a" * 1000  # 1000 'a' characters

    payload = {
        "title": unique_title,
        "description": description
    }

    # Create the task
    response = requests.post(
        f"{BASE_URL}/tasks/",
        json=payload,
        timeout=20
    )

    # Assert that the creation was successful (201 Created)
    assert response.status_code == 201, (
        f"Expected status code 201, got {response.status_code}. "
        f"Response body: {response.text}"
    )

    data = response.json()

    # Assert that the returned description matches the sent description
    assert "description" in data, "Response JSON does not contain 'description' field."
    assert data["description"] == description, (
        "Returned description does not match the sent description."
    )
    # Ensure the description length is exactly 1000 characters (no truncation)
    assert len(data["description"]) == len(description), (
        f"Returned description length {len(data['description'])} "
        f"does not match expected length {len(description)}."
    )

    # Optional: Verify that other returned fields are present and of expected type
    assert data.get("title") == unique_title, "Returned title does not match."
    assert isinstance(data.get("id"), int), "Returned 'id' is not an integer."
    assert isinstance(data.get("created_at"), str), "Returned 'created_at' is not a string."

    # Clean up: delete the created task to avoid side effects
    task_id = data["id"]
    delete_response = requests.delete(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20
    )
    # The delete operation should succeed with 204 No Content
    assert delete_response.status_code == 204, (
        f"Cleanup failed: expected status 204, got {delete_response.status_code}."
    )
