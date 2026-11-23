import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 20  # seconds per request


def test_create_todo_missing_title():
    """
    Test that creating a todo without a title returns 400 Bad Request
    and contains the expected validation error message.
    """
    # Generate unique user credentials
    unique_id = uuid.uuid4().hex
    email = f"test_{unique_id}@example.com"
    password = "Password123!"

    # Register the user
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
        timeout=TIMEOUT,
    )
    assert register_resp.status_code == 200, (
        f"User registration failed: {register_resp.status_code} {register_resp.text}"
    )

    # Log in to obtain an access token
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, (
        f"Login failed: {login_resp.status_code} {login_resp.text}"
    )
    login_data = login_resp.json()
    access_token = login_data.get("accessToken")
    assert access_token, "Access token not found in login response"

    # Attempt to create a todo without a title
    headers = {"Authorization": f"Bearer {access_token}"}
    # Empty body to trigger validation error
    todo_resp = requests.post(
        f"{BASE_URL}/todos",
        json={},
        headers=headers,
        timeout=TIMEOUT,
    )
    assert todo_resp.status_code == 400, (
        f"Expected 400 Bad Request, got {todo_resp.status_code}: {todo_resp.text}"
    )

    # Verify the response contains the expected validation error message
    # The exact wording may vary; we check for the key phrase.
    assert (
        "The Title field is required." in todo_resp.text
    ), f"Validation error message not found: {todo_resp.text}"
    # Note: The OpenAPI spec does not specify the exact error format,
    # so we rely on the presence of the key phrase.
