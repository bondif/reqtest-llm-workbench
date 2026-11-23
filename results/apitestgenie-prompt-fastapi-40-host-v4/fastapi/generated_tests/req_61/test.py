import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_signup_email_null():
    """
    Attempt to register a new user with a null email.
    Expect a 422 Unprocessable Entity response due to validation error.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": None,          # Email is intentionally set to null
        "password": "validpass123",
        "full_name": "Test User"
    }
    headers = {"Content-Type": "application/json"}

    response = requests.post(url, json=payload, headers=headers, timeout=20)

    assert response.status_code == 422, (
        f"Expected status 422, got {response.status_code}. "
        f"Response body: {response.text}"
    )
