import uuid

import pytest
import requests

BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 20  # seconds


@pytest.fixture
def token():
    """
    Register a new user and log in to obtain a JWT access token.
    """
    # Use a unique email to avoid conflicts with existing users.
    email = f"test_{uuid.uuid4().hex}@example.com"
    password = "Password123!"

    # Register the user.
    register_payload = {"email": email, "password": password}
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json=register_payload,
        timeout=TIMEOUT,
    )
    assert (
        register_resp.status_code == 200
    ), f"User registration failed: {register_resp.status_code} {register_resp.text}"

    # Log in to obtain the access token.
    login_payload = {"email": email, "password": password}
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload,
        timeout=TIMEOUT,
    )
    assert (
        login_resp.status_code == 200
    ), f"User login failed: {login_resp.status_code} {login_resp.text}"

    login_data = login_resp.json()
    assert (
        "accessToken" in login_data
    ), "Login response does not contain 'accessToken' field"

    return login_data["accessToken"]


def test_delete_nonexistent_todo_returns_404(token):
    """
    Verify that attempting to delete a non-existent todo item returns a 404 Not Found status.
    """
    headers = {"Authorization": f"Bearer {token}"}
    delete_resp = requests.delete(
        f"{BASE_URL}/todos/99999",
        headers=headers,
        timeout=TIMEOUT,
    )
    assert (
        delete_resp.status_code == 404
    ), f"Expected 404 Not Found, got {delete_resp.status_code} {delete_resp.text}"
