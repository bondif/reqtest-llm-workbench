import uuid

import pytest
import requests

BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 20  # seconds


def test_put_todo_with_mismatched_id_returns_400():
    """
    Test that updating a todo with a mismatched id in the request body returns 400 Bad Request.
    """
    # Generate unique user credentials
    email = f"test_{uuid.uuid4().hex}@example.com"
    password = "Password123!"

    # Register the user
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
        headers={"Content-Type": "application/json"},
        timeout=TIMEOUT,
    )
    assert register_resp.status_code == 200, f"Registration failed: {register_resp.text}"

    # Login to obtain JWT token
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
        headers={"Content-Type": "application/json"},
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_data = login_resp.json()
    # The spec defines tokenType and accessToken; we use accessToken for the Authorization header
    access_token = login_data.get("accessToken")
    assert access_token, "Missing accessToken in login response"

    auth_headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {access_token}",
    }

    # Create a new todo; the response should contain an 'id' field
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": "Test Todo"},
        headers=auth_headers,
        timeout=TIMEOUT,
    )
    assert create_resp.status_code == 201, f"Todo creation failed: {create_resp.text}"
    todo_data = create_resp.json()
    todo_id = todo_data.get("id")
    assert isinstance(todo_id, int), "Todo ID is missing or not an integer"

    # Prepare a different id for the update request body
    mismatched_id = todo_id + 1  # Ensure Y != X
    # The spec allows an 'id' field in the request body; we intentionally set it to a different value
    update_resp = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json={"id": mismatched_id, "title": "Updated Title"},
        headers=auth_headers,
        timeout=TIMEOUT,
    )
    # The requirement explicitly expects a 400 Bad Request when the id in the body does not match the path id
    assert update_resp.status_code == 400, (
        f"Expected 400 Bad Request for mismatched id, got {update_resp.status_code}: {update_resp.text}"
    )
    # Optionally, we could check that the response contains an error message, but the spec does not mandate it
    # assert "error" in update_resp.json(), "Expected error message in response body"
