import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_password_update_validation_error():
    """
    Test that attempting to update the password with a current_password that is too short
    results in a 422 Unprocessable Entity response.
    """

    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test52@example.com",
        "password": "oldpass123",
    }
    signup_resp = requests.post(
        signup_url, json=signup_payload, timeout=TIMEOUT
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert "id" in signup_data, "Signup response missing user id"

    # 2. Log in to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "test52@example.com",
        "password": "oldpass123",
        "grant_type": "password",
    }
    login_resp = requests.post(
        login_url, data=login_payload, timeout=TIMEOUT
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_data = login_resp.json()
    assert "access_token" in login_data, "Login response missing access token"
    token = login_data["access_token"]

    # 3. Attempt to update the password with an invalid current_password length
    update_pw_url = f"{BASE_URL}/api/v1/users/me/password"
    update_pw_payload = {
        "current_password": "1234567",  # 7 characters, below the required minLength of 8
        "new_password": "newpass123",
    }
    headers = {"Authorization": f"Bearer {token}"}
    update_pw_resp = requests.patch(
        update_pw_url, json=update_pw_payload, headers=headers, timeout=TIMEOUT
    )
    # Expected behavior: validation error (422)
    assert (
        update_pw_resp.status_code == 422
    ), f"Expected 422, got {update_pw_resp.status_code}"
    update_pw_data = update_pw_resp.json()
    # The OpenAPI spec defines a 422 response with an HTTPValidationError containing a 'detail' field
    assert (
        "detail" in update_pw_data
    ), "Validation error response missing 'detail' field"
    # Optional: ensure that the error message references the minLength constraint
    # (this is not strictly required but provides stronger evidence of correct validation)
    error_messages = [err.get("msg", "") for err in update_pw_data.get("detail", [])]
    assert any(
        "minLength" in msg or "at least 8 characters" in msg for msg in error_messages
    ), "Validation error does not mention minLength constraint"
