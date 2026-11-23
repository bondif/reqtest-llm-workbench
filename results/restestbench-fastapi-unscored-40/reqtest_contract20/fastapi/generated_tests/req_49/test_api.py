import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_signup_full_name_too_long():
    """
    Attempt to register a new user with a full_name of exactly 256 characters.
    The OpenAPI spec does not specify a maximum length for full_name, but the
    requirement explicitly expects a validation error (422) for this case.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test49@example.com",
        "password": "validpass123",
        "full_name": "a" * 256  # 256 characters
    }

    response = requests.post(url, json=payload, timeout=20)

    assert response.status_code == 422, (
        f"Expected status code 422 for too-long full_name, "
        f"but got {response.status_code}"
    )
