import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def generate_unique_email():
    """Generate a unique email address for testing."""
    return f"{uuid.uuid4().hex}@example.com"

def test_register_existing_email_rejected():
    """
    Verify that registering a user with an email that already exists
    results in a 422 Unprocessable Entity response.
    """
    # Step 1: Create a user with a unique email
    email = generate_unique_email()
    payload = {
        "email": email,
        "password": "Password123",
        "full_name": "Test User"
    }
    response_first = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload,
        timeout=20
    )
    assert response_first.status_code == 200, (
        f"Initial user creation failed: {response_first.text}"
    )

    # Step 2: Attempt to register another user with the same email
    response_second = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload,
        timeout=20
    )

    # Step 3: Assert that the API rejects the duplicate registration
    assert response_second.status_code == 422, (
        f"Expected 422 for duplicate email, got {response_second.status_code}: "
        f"{response_second.text}"
    )

    # Optional: Verify that the response contains a validation error detail
    json_resp = response_second.json()
    assert "detail" in json_resp, "Response JSON should contain 'detail' key"
    assert isinstance(json_resp["detail"], list), "'detail' should be a list"
    # Check that at least one error message mentions the email field
    email_error_found = any(
        error.get("loc") and "email" in error.get("loc") for error in json_resp["detail"]
    )
    assert email_error_found, "Validation error should reference the 'email' field"
