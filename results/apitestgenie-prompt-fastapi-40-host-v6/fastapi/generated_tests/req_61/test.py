import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_signup_with_null_email():
    """
    Verify that attempting to register a user with a null email
    results in a 422 Unprocessable Entity response.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": None,
        "password": "validpass123",
        "full_name": "Test User"
    }
    response = requests.post(url, json=payload, timeout=20)
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"
