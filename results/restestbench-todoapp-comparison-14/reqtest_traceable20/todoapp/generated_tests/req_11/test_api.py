import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 20  # seconds


def test_put_nonexistent_todo_returns_404():
    """
    Register a new user, log in to obtain a JWT, then attempt to update a
    non-existent todo item (id=99999). The service must respond with a
    404 Not Found status code.
    """
    # Generate unique test credentials
    email = f"test_{uuid.uuid4().hex}@example.com"
    password = "Password123!"

    # 1. Register the user
    register_payload = {"email": email, "password": password}
    reg_resp = requests.post(
        f"{BASE_URL}/users/register",
        json=register_payload,
        timeout=TIMEOUT,
    )
    assert reg_resp.status_code == 200, (
        f"User registration failed: {reg_resp.status_code} {reg_resp.text}"
    )

    # 2. Log in to obtain access token
    login_payload = {"email": email, "password": password}
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload,
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, (
        f"User login failed: {login_resp.status_code} {login_resp.text}"
    )
    token = login_resp.json().get("accessToken")
    assert token, "Login response did not contain an access token"

    # 3. Attempt to update a non-existent todo
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    todo_payload = {"id": 99999, "title": "Test", "isComplete": False}
    put_resp = requests.put(
        f"{BASE_URL}/todos/99999",
        json=todo_payload,
        headers=headers,
        timeout=TIMEOUT,
    )

    # 4. Verify the response status code is 404 Not Found
    assert put_resp.status_code == 404, (
        f"Expected 404 for non-existent todo, got {put_resp.status_code}"
    )

    # Note: The OpenAPI spec does not define the response body for a 404
    # on PUT /todos/{id}. Therefore, we only assert the status code.
    # If the service returns a different status code (e.g., 200 or 201),
    # this test will fail, indicating a defect.
