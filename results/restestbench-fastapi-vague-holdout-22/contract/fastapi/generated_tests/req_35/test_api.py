import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_register_duplicate_email():
    """
    Test that registering a user with an existing email is rejected.

    The OpenAPI spec for POST /api/v1/users/signup defines a 200 success
    response and a 422 validation error response.  The test creates a user
    with a unique email, then attempts to create another user with the
    same email and expects a 422 status code.
    """
    # Generate a unique email address for the test user
    unique_email = f"testuser+{uuid.uuid4().hex}@example.com"
    password = "Password123!"

    # First registration should succeed
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    payload = {"email": unique_email, "password": password}
    resp = requests.post(signup_url, json=payload, timeout=20)
    assert resp.status_code == 200, f"Expected 200 on first signup, got {resp.status_code}"

    # Second registration with the same email should be rejected
    resp_dup = requests.post(signup_url, json=payload, timeout=20)
    assert resp_dup.status_code == 422, (
        f"Expected 422 on duplicate signup, got {resp_dup.status_code}"
    )
    # Optional: verify that the response contains a validation error message
    # (the exact structure is not specified in the spec, so we only check JSON)
    try:
        error_content = resp_dup.json()
    except ValueError:
        pytest.fail("Duplicate signup response is not valid JSON")
    assert isinstance(error_content, dict), "Error response should be a JSON object"
    # The spec does not define the exact error payload, so we do not assert its contents.
