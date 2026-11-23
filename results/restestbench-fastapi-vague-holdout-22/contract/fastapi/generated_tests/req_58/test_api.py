import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_update_user_invalid_email_rejects():
    """
    Test that updating the user profile with an invalid email format
    results in a 422 Validation Error.
    """
    # Create a unique user
    unique_email = f"test_{uuid.uuid4().hex}@example.com"
    password = "Password123!"

    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {"email": unique_email, "password": password}
    signup_resp = requests.post(
        signup_url, json=signup_payload, timeout=TIMEOUT
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"

    # Obtain an access token for the new user
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": unique_email,
        "password": password,
    }
    login_resp = requests.post(
        login_url, data=login_payload, timeout=TIMEOUT
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token = login_resp.json().get("access_token")
    assert token, "No access token received"

    # Attempt to update the user's email with an invalid format
    patch_url = f"{BASE_URL}/api/v1/users/me"
    patch_payload = {"email": "invalid@"}  # intentionally malformed
    headers = {"Authorization": f"Bearer {token}"}
    patch_resp = requests.patch(
        patch_url, json=patch_payload, headers=headers, timeout=TIMEOUT
    )

    # The service should reject the invalid email with a 422 status code
    assert patch_resp.status_code == 422, (
        f"Expected 422 for invalid email, got {patch_resp.status_code}: "
        f"{patch_resp.text}"
    )
    # Optionally, verify that the response contains a validation error message
    # (the exact structure is not specified in the spec, so we only check for
    # presence of a 'detail' key if available)
    if "detail" in patch_resp.json():
        assert isinstance(patch_resp.json()["detail"], list) or isinstance(
            patch_resp.json()["detail"], str
        ), "Unexpected format of validation error detail"
    else:
        # If the service does not provide a 'detail' key, we still consider the test passed
        pass
