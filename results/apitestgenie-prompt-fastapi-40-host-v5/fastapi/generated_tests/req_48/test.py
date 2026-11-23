import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_register_user_password_length_validation():
    """
    Verify that registering a user with a password longer than the allowed
    maximum length results in a 422 Validation Error.
    """
    # 129 'a' characters to exceed the maxLength of 40
    long_password = "a" * 129
    payload = {
        "email": "test48@example.com",
        "password": long_password,
        "full_name": "Test User"
    }

    response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload,
        timeout=20
    )

    # Assert the status code is 422 (validation error)
    assert response.status_code == 422, (
        f"Expected status 422, got {response.status_code}. "
        f"Response body: {response.text}"
    )

    # Optional: ensure the response contains validation details
    json_resp = response.json()
    assert "detail" in json_resp, "Response JSON should contain 'detail' key for validation errors."
