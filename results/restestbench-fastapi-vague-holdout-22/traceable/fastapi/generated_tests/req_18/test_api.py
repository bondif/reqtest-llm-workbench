import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_reset_password_with_invalid_token():
    """
    Test that attempting to reset a password with an invalid token is rejected.

    The OpenAPI specification defines the /api/v1/reset-password/ endpoint to
    return a 200 status code on success and a 422 status code on validation
    errors.  An invalid token should be considered a validation error, so the
    service must respond with 422 and include a detail field describing the
    problem.

    This test asserts:
      1. The response status code is 422 (i.e., not 200).
      2. The response body is JSON and contains a "detail" key.
      3. The "detail" value is a list of error objects with the expected
         structure (loc, msg, type).
    """
    # Generate a unique, obviously invalid token
    invalid_token = f"invalid-token-{uuid.uuid4()}"
    new_password = "ValidPass123"  # Meets minLength 8 and maxLength 40

    payload = {"token": invalid_token, "new_password": new_password}
    url = f"{BASE_URL}/api/v1/reset-password/"

    response = requests.post(url, json=payload, timeout=TIMEOUT)

    # 1. The request should not succeed (status code 200)
    assert response.status_code != 200, (
        f"Expected non-200 status code for invalid token, got {response.status_code}"
    )

    # 2. The status code should be 422 as per the spec for validation errors
    assert response.status_code == 422, (
        f"Expected 422 status code for invalid token, got {response.status_code}"
    )

    # 3. The response body should be JSON
    try:
        resp_json = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    # 4. The JSON should contain a "detail" key
    assert "detail" in resp_json, 'Response JSON does not contain "detail" key'

    # 5. The "detail" should be a list of error objects
    detail = resp_json["detail"]
    assert isinstance(detail, list), f'"detail" is not a list: {detail!r}'

    # 6. Each error object should have "loc", "msg", and "type" keys
    for idx, error in enumerate(detail):
        assert isinstance(error, dict), f'Error at index {idx} is not a dict: {error!r}'
        for key in ("loc", "msg", "type"):
            assert key in error, f'Error object missing key "{key}": {error!r}'
            # No further validation of the content of these keys is performed
            # because the exact error message is implementation dependent.
