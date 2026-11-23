import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_reset_password_invalid_length():
    """
    Attempt to reset password with a token and a new_password that is too short.
    The API should return a 422 Validation Error because the password length
    does not meet the minimum requirement (8 characters). The token validation
    occurs after field validation, so the 422 must be due to the password length.
    """
    url = f"{BASE_URL}/api/v1/reset-password/"
    payload = {
        "token": "fake-token",
        "new_password": "1234567"  # exactly 7 characters, below the required 8
    }

    # Send the request with a finite timeout to avoid hanging tests
    response = requests.post(url, json=payload, timeout=20)

    # Assert that the status code is 422 (validation error)
    assert response.status_code == 422, (
        f"Expected status 422 for invalid password length, got {response.status_code}"
    )

    # Parse the JSON response
    try:
        resp_json = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    # The OpenAPI spec defines the response schema as HTTPValidationError
    # which contains a 'detail' field that is a list of ValidationError objects.
    assert "detail" in resp_json, "Response JSON does not contain 'detail' key"

    detail = resp_json["detail"]
    assert isinstance(detail, list), "'detail' should be a list"

    # Verify that the validation error refers to the 'new_password' field.
    # This ensures the 422 is due to field validation, not token validation.
    new_password_error_found = any(
        isinstance(item, dict) and
        "loc" in item and
        "new_password" in item["loc"]
        for item in detail
    )
    assert new_password_error_found, (
        "Validation error for 'new_password' not found in response detail"
    )

    # Optional: check that the error message mentions the minimum length requirement.
    # The exact wording may vary, so we only check for a substring that is common.
    # If the wording changes, this assertion may need to be updated.
    min_length_msg_found = any(
        isinstance(item, dict) and
        "msg" in item and
        ("at least 8 characters" in item["msg"] or "minimum length" in item["msg"])
        for item in detail
    )
    # This assertion is not strictly required by the specification but helps
    # confirm that the error is about password length.
    assert min_length_msg_found, (
        "Validation error message does not mention minimum length requirement"
    )
