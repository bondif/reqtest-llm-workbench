import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_signup_full_name_too_long():
    """
    Attempt to register a new user with a full_name that is 256 characters long.
    The API should return a 422 validation error because the maximum allowed length is 255.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test49@example.com",
        "password": "validpass123",
        "full_name": "a" * 256  # 256 characters
    }

    response = requests.post(url, json=payload, timeout=20)

    # Assert that the API returns a 422 Unprocessable Entity status code
    assert response.status_code == 422, (
        f"Expected status 422, got {response.status_code}. "
        f"Response body: {response.text}"
    )
