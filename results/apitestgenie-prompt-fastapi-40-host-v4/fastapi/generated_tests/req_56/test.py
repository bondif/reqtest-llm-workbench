import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_reset_password_invalid_length():
    """
    Verify that providing a new_password shorter than the required minimum length
    results in a 422 Unprocessable Entity response.
    """
    url = f"{BASE_URL}/api/v1/reset-password/"
    payload = {
        "token": "fake-token",
        "new_password": "1234567"  # 7 characters, below the minLength of 8
    }
    response = requests.post(url, json=payload, timeout=20)

    # The API should return a 422 status code due to validation error on new_password length
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"

    # Optional: verify that the error message references the new_password field
    try:
        error_detail = response.json().get("detail", [])
        assert any(
            err.get("loc") == ["new_password"] for err in error_detail
        ), "Error detail does not reference 'new_password'"
    except ValueError:
        pytest.fail("Response is not valid JSON")
