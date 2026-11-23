import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_register_user_with_null_password():
    """
    Verify that registering a user with a null password results in a 422 Validation Error.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test62@example.com",
        "password": None,          # Explicitly set to null to trigger validation
        "full_name": "Test User"
    }

    response = requests.post(url, json=payload, timeout=20)

    # Assert that the API returns a 422 status code for the invalid request
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"

    # Optional: Verify that the response contains validation error details
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    assert "detail" in data, "Response JSON should contain a 'detail' field with validation errors"
