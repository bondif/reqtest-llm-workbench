import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def generate_random_password(length: int = 10) -> str:
    """Generate a random alphanumeric string that is unlikely to match the real password."""
    random_str = uuid.uuid4().hex[:length]
    # Ensure the random string does not accidentally equal the real password
    while random_str == "password123":
        random_str = uuid.uuid4().hex[:length]
    return random_str

def test_incorrect_password_change():
    """
    Test that attempting to change the authenticated user's password to a new password
    that is the same as the current password (and does not match the real password)
    results in a 400 response with a detail message 'Incorrect password'.
    """
    # Step 1: Sign in using the built-in admin account to obtain an access token
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    token_payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    token_response = requests.post(
        token_url,
        data=token_payload,
        timeout=20,
    )
    # Assert that the token request succeeded
    assert token_response.status_code == 200, f"Token request failed with status {token_response.status_code}"
    token_json = token_response.json()
    assert "access_token" in token_json, "Token response missing 'access_token'"
    access_token = token_json["access_token"]

    # Step 2: Attempt to change the password with a random string that does not match the real password
    random_password = generate_random_password()
    password_change_url = f"{BASE_URL}/api/v1/users/me/password"
    password_payload = {
        "current_password": random_password,
        "new_password": random_password,
    }
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    password_response = requests.patch(
        password_change_url,
        json=password_payload,
        headers=headers,
        timeout=20,
    )

    # Assert that the response status is 400
    assert password_response.status_code == 400, (
        f"Expected status 400, got {password_response.status_code}"
    )

    # Assert that the response body contains the expected detail message
    response_json = password_response.json()
    assert "detail" in response_json, "Response JSON missing 'detail' key"
    assert response_json["detail"] == "Incorrect password", (
        f"Expected detail 'Incorrect password', got {response_json['detail']}"
    )
    # The test will fail if any of the above assertions are not met, indicating a defect.
