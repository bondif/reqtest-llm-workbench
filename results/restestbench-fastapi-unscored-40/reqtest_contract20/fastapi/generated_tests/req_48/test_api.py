import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_signup_password_length_validation():
    """
    Attempt to register a new user with a password of exactly 129 characters.
    The service should reject this with a 422 Validation Error.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test48@example.com",
        "password": "a" * 129,
        "full_name": "Test User"
    }
    response = requests.post(url, json=payload, timeout=20)
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"
