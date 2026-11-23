import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_user_registration_invalid_email():
    """
    Test that the user registration endpoint rejects an invalid email format.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "not-an-email",          # Invalid email format
        "password": "ValidPass123",       # Meets password constraints
        "full_name": "Test User"
    }

    response = requests.post(url, json=payload, timeout=20)

    # Expect a 422 Unprocessable Entity due to validation error
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"

    # Optional: Verify that the response contains a validation error for the email field
    try:
        error_detail = response.json().get("detail", [])
        email_errors = [err for err in error_detail if "email" in err.get("loc", [])]
        assert email_errors, "No validation error found for the email field."
    except ValueError:
        pytest.fail("Response is not valid JSON.")
