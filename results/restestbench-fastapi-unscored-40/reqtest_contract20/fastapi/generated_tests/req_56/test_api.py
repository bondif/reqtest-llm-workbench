import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_reset_password_invalid_length():
    """
    Attempt to reset password with a token and a new_password of exactly 7 characters.
    The service should perform field validation before token validation and return
    a 422 Validation Error for the invalid password length.
    """
    url = f"{BASE_URL}/api/v1/reset-password/"
    payload = {"token": "fake-token", "new_password": "1234567"}  # 7 characters as required
    response = requests.post(url, json=payload, timeout=20)

    # The OpenAPI spec lists 422 as the error response for validation errors.
    assert response.status_code == 422, (
        f"Expected status code 422 for validation error, got {response.status_code}"
    )
