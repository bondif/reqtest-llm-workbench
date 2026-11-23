import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:5000"

def test_delete_nonexistent_todo_returns_404():
    """
    Test that attempting to delete a non-existent todo returns 404 Not Found.
    The test registers a new user, logs in to obtain an access token,
    and then attempts to delete a todo with an ID that does not exist.
    """

    # Generate a unique email to avoid conflicts with existing users
    unique_email = f"test_{uuid.uuid4().hex}@example.com"
    password = "Password123!"

    # Register the new user
    register_payload = {"email": unique_email, "password": password}
    register_response = requests.post(
        f"{BASE_URL}/users/register",
        json=register_payload,
        timeout=20,
    )
    assert (
        register_response.status_code == 200
    ), f"Registration failed: {register_response.status_code} {register_response.text}"

    # Log in to obtain an access token
    login_payload = {"email": unique_email, "password": password}
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload,
        timeout=20,
    )
    assert (
        login_response.status_code == 200
    ), f"Login failed: {login_response.status_code} {login_response.text}"
    login_json = login_response.json()
    access_token = login_json.get("accessToken")
    assert access_token, "Access token missing in login response"

    # Attempt to delete a non-existent todo (ID 99999)
    headers = {"Authorization": f"Bearer {access_token}"}
    delete_response = requests.delete(
        f"{BASE_URL}/todos/99999",
        headers=headers,
        timeout=20,
    )
    assert (
        delete_response.status_code == 404
    ), f"Expected 404 Not Found for deleting non-existent todo, got {delete_response.status_code}"
