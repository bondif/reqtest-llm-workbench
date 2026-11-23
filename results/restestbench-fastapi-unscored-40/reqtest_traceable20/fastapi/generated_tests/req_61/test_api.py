import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_signup_with_null_email_returns_422():
    """
    Attempt to register a new user via POST /api/v1/users/signup with email set to null,
    password 'validpass123', and full_name 'Test User'. Verify the response status is 422
    (validation error) and that the response contains the expected validation error details.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": None,
        "password": "validpass123",
        "full_name": "Test User"
    }

    response = requests.post(url, json=payload, timeout=20)

    # Assert that the service returns a 422 Unprocessable Entity status code
    assert response.status_code == 422, f"Expected status 422, got {response.status_code}"

    # The 422 response should contain a JSON body with validation error details
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    # The presence of 'detail' key is documented in the OpenAPI spec for 422 responses
    assert "detail" in data, "Response JSON missing 'detail' key"
    assert isinstance(data["detail"], list), "'detail' should be a list"
    # Optional: ensure that at least one validation error refers to the 'email' field
    # (this is documented behavior but not strictly required by the requirement)
    email_error_present = any(
        isinstance(error.get("loc"), list) and "email" in error.get("loc", [])
        for error in data["detail"]
    )
    assert email_error_present, "No validation error reported for the 'email' field"
