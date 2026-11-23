import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_signup_full_name_exceeds_max_length():
    """
    Attempt to register a user with a full_name longer than 255 characters.
    Expect a 422 Validation Error response.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test49@example.com",
        "password": "validpass123",
        "full_name": "a" * 256  # 256 characters
    }
    headers = {"Content-Type": "application/json"}

    response = requests.post(url, json=payload, headers=headers, timeout=20)

    assert response.status_code == 422, (
        f"Expected status 422, got {response.status_code}. "
        f"Response body: {response.text}"
    )
