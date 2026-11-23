import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_signup_with_null_email():
    """
    Attempt to register a user with a null email.
    Expect a 422 validation error response.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": None,          # Intentionally null to trigger validation error
        "password": "validpass123",
        "full_name": "Test User"
    }

    response = requests.post(url, json=payload, timeout=20)

    # Assert that the API returns a 422 status code
    assert response.status_code == 422, (
        f"Expected status 422, got {response.status_code}. "
        f"Response body: {response.text}"
    )

    # Optional: Verify that the response contains validation error details
    try:
        error_content = response.json()
    except ValueError:
        pytest.fail(f"Response is not valid JSON: {response.text}")

    assert "detail" in error_content, "Response JSON should contain 'detail' field"
    assert isinstance(error_content["detail"], list), "'detail' should be a list"
