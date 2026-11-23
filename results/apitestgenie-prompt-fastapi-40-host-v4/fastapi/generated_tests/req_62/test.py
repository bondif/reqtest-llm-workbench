import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_signup_with_null_password_returns_422():
    """
    Verify that attempting to register a user with a null password
    results in a 422 Unprocessable Entity response.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test62@example.com",
        "password": None,          # Intentionally null to trigger validation error
        "full_name": "Test User"
    }

    response = requests.post(url, json=payload, timeout=20)

    # Assert that the status code is 422
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"

    # Optional: Verify that the response contains validation error details
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    assert "detail" in data, "Response JSON should contain 'detail' key for validation errors"
    assert isinstance(data["detail"], list), "'detail' should be a list of validation errors"
