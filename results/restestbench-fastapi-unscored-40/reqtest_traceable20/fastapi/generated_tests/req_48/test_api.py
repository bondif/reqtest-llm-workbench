import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_signup_password_too_long():
    """
    Attempt to register a new user with a password that exceeds the maximum allowed length.
    The service should respond with a 422 Validation Error.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test48@example.com",
        "password": "a" * 129,  # 129 characters, exceeding the maxLength of 40
        "full_name": "Test User"
    }

    response = requests.post(url, json=payload, timeout=20)

    # Expected behavior: status code 422
    assert response.status_code == 422, f"Expected status 422, got {response.status_code}"

    # The 422 response should contain a validation error detail as per the OpenAPI spec
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    assert "detail" in data, "Response JSON missing 'detail' key"
    assert isinstance(data["detail"], list), "'detail' should be a list of validation errors"
    # Note: We do not assert specific error messages to avoid inventing undocumented behavior.
