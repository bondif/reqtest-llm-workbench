import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_signup_password_too_long():
    """
    Verify that attempting to register a user with a password longer than the
    allowed maximum length results in a 422 Unprocessable Entity response.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test48@example.com",
        "password": "a" * 129,  # 129 characters, exceeds maxLength 40
        "full_name": "Test User"
    }

    response = requests.post(url, json=payload, timeout=20)

    # The API should return a 422 status code for validation errors
    assert response.status_code == 422, (
        f"Expected status 422, got {response.status_code}. "
        f"Response body: {response.text}"
    )

    # Optional: ensure the response contains validation error details
    try:
        error_detail = response.json()
    except ValueError:
        pytest.fail(f"Response is not valid JSON: {response.text}")

    assert "detail" in error_detail, "Response JSON should contain 'detail' key"
    assert isinstance(error_detail["detail"], list), "'detail' should be a list"
    # Check that at least one error refers to the password field
    password_errors = [
        err for err in error_detail["detail"]
        if isinstance(err, dict) and err.get("loc") and "password" in err["loc"]
    ]
    assert password_errors, "Expected validation error for 'password' field"
