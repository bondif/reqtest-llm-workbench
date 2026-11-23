import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_reset_password_invalid_length():
    """
    Verify that providing a new_password shorter than the required minimum length
    results in a 422 Validation Error, even if the token is invalid.
    """
    payload = {
        "token": "fake-token",
        "new_password": "1234567"  # 7 characters, below the minLength of 8
    }

    response = requests.post(
        f"{BASE_URL}/api/v1/reset-password/",
        json=payload,
        timeout=20
    )

    assert response.status_code == 422, (
        f"Expected status 422, got {response.status_code}. "
        f"Response body: {response.text}"
    )
