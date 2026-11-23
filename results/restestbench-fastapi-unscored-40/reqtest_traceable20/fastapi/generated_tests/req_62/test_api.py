import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_signup_null_password():
    """
    Attempt to register a new user with a null password.
    The service should respond with a 422 Validation Error.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test62@example.com",
        "password": None,
        "full_name": "Test User"
    }
    response = requests.post(url, json=payload, timeout=20)
    assert response.status_code == 422, f"Expected status 422, got {response.status_code}"
