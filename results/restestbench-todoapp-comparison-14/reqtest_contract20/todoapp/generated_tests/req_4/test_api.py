import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 20  # seconds per request


def test_get_nonexistent_todo_returns_404():
    # Generate a unique email to avoid conflicts with existing users
    unique_email = f"test_{uuid.uuid4().hex}@example.com"
    password = "Password123!"

    # Register a new user
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": unique_email, "password": password},
        timeout=TIMEOUT,
    )
    assert register_resp.status_code == 200, (
        f"User registration failed: {register_resp.status_code} {register_resp.text}"
    )

    # Log in to obtain an access token
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": unique_email, "password": password},
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, (
        f"Login failed: {login_resp.status_code} {login_resp.text}"
    )
    login_data = login_resp.json()
    assert "accessToken" in login_data, "Login response missing accessToken"
    token = login_data["accessToken"]

    # Attempt to retrieve a non-existent todo (ID 99999)
    todo_resp = requests.get(
        f"{BASE_URL}/todos/99999",
        headers={"Authorization": f"Bearer {token}"},
        timeout=TIMEOUT,
    )
    assert todo_resp.status_code == 404, (
        f"Expected 404 for non-existent todo, got {todo_resp.status_code}"
    )
    # Optional: verify that the response body indicates not found
    # (not required by the specification, but can be useful for debugging)
    # assert "not found" in todo_resp.text.lower() or todo_resp.json().get("detail") == "Not Found"
