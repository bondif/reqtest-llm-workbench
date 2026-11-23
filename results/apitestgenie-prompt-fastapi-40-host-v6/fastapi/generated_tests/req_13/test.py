import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def generate_unique_email():
    """Generate a unique email address for testing."""
    return f"{uuid.uuid4().hex}@example.com"

@pytest.fixture
def registered_user():
    """Register a new user and return its credentials."""
    email = generate_unique_email()
    password = "TestPass123"
    full_name = "Test User"

    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }

    response = requests.post(signup_url, json=signup_payload, timeout=20)
    assert response.status_code == 200, f"Signup failed: {response.text}"
    user_data = response.json()
    assert "id" in user_data, "Signup response missing user id"

    return {
        "email": email,
        "password": password,
        "user_id": user_data["id"]
    }

def test_incorrect_login_after_registration(registered_user):
    """
    After registering a user, attempt to log in with the correct email
    but an incorrect password. Expect a 400 status and a specific error message.
    """
    login_url = f"{BASE_URL}/api/v1/login/access-token"

    # Use the registered email but a wrong password
    login_payload = {
        "grant_type": "password",
        "username": registered_user["email"],
        "password": "WrongPass123",  # Incorrect password
        "scope": "",
        "client_id": None,
        "client_secret": None
    }

    # The login endpoint expects form-encoded data
    response = requests.post(
        login_url,
        data=login_payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=20
    )

    # Verify the response status code and error detail
    assert response.status_code == 400, (
        f"Expected status 400, got {response.status_code}. Response: {response.text}"
    )
    json_resp = response.json()
    assert "detail" in json_resp, "Response missing 'detail' field"
    assert json_resp["detail"] == "Incorrect email or password", (
        f"Unexpected error message: {json_resp['detail']}"
    )
