import json
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_user_registration_invalid_email():
    """
    Test that the user registration endpoint rejects an invalid email format.
    The OpenAPI spec defines a 422 Validation Error response for invalid input.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "not-an-email",
        "password": "Password123",
        "full_name": "Test User"
    }
    headers = {"Content-Type": "application/json"}

    response = requests.post(url, data=json.dumps(payload), headers=headers, timeout=20)

    # The service must return a 422 status code for validation errors.
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"

    # The response body should conform to the HTTPValidationError schema.
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    # The schema requires a 'detail' key containing a list of validation errors.
    assert "detail" in data, "Response JSON missing 'detail' key"
    assert isinstance(data["detail"], list), "'detail' should be a list"

    # At least one error should reference the 'email' field.
    email_error_found = any(
        isinstance(item, dict) and "loc" in item and "email" in item["loc"]
        for item in data["detail"]
    )
    assert email_error_found, "No validation error referencing 'email' field found"
