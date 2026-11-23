import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_reset_password_with_invalid_token():
    """
    Verify that resetting a password with an invalid token is rejected.
    """
    payload = {
        "token": "invalidtoken123",   # deliberately invalid
        "new_password": "NewPass123"  # meets length requirements
    }

    response = requests.post(
        f"{BASE_URL}/api/v1/reset-password/",
        json=payload,
        timeout=20
    )

    # The request should not succeed
    assert response.status_code != 200, f"Unexpected success: {response.text}"

    # According to the spec, validation errors return 422
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"

    # The body should contain a validation error detail
    data = response.json()
    assert "detail" in data, "Response missing 'detail' field for validation errors"
    assert isinstance(data["detail"], list), "'detail' should be a list"
