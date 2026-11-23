import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_reset_password_invalid_token():
    """
    Test that attempting to reset a password with an invalid token is rejected.
    The OpenAPI spec defines a 422 Validation Error response for invalid input.
    """
    url = f"{BASE_URL}/api/v1/reset-password/"
    payload = {
        "token": "invalid-token-123",  # deliberately invalid token
        "new_password": "NewPass123!"
    }
    headers = {"Content-Type": "application/json"}

    response = requests.post(url, json=payload, headers=headers, timeout=20)

    # The service should reject the request with a 422 status code.
    assert response.status_code == 422, (
        f"Expected status 422 for invalid token, got {response.status_code}"
    )
    # Optionally, ensure the response is JSON (common for error responses)
    try:
        response.json()
    except ValueError:
        pytest.fail("Response body is not valid JSON")
    # No further assertions on the response body are made because the spec does not
    # define the error payload structure.
