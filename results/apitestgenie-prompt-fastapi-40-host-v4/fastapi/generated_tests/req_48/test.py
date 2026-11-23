import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_signup_password_too_long():
    """
    Verify that attempting to register a user with a password longer than the
    allowed maximum length results in a 422 Validation Error.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test48@example.com",
        "password": "a" * 129,  # 129 characters, exceeds maxLength 40
        "full_name": "Test User"
    }

    response = requests.post(url, json=payload, timeout=20)

    # The API should return a 422 Unprocessable Entity status code
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"

    # Optional: verify that the response contains validation error details
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    assert "detail" in data, "Response JSON should contain 'detail' field"
    assert isinstance(data["detail"], list), "'detail' should be a list of errors"
