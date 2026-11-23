import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_signup_email_null_returns_422():
    """
    Attempt to register a new user via POST /api/v1/users/signup with email set to null,
    password 'validpass123', and full_name 'Test User'. Verify the response status is 422.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": None,          # Explicitly set to null to trigger validation error
        "password": "validpass123",
        "full_name": "Test User"
    }

    response = requests.post(url, json=payload, timeout=20)

    assert response.status_code == 422, (
        f"Expected status 422 for null email, got {response.status_code}. "
        f"Response body: {response.text}"
    )
