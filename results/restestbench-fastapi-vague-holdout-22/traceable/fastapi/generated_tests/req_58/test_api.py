import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request


@pytest.fixture(scope="module")
def auth_token():
    """
    Create a new user and obtain an OAuth2 access token for that user.
    """
    # Unique test user credentials
    test_email = f"test_{uuid.uuid4().hex}@example.com"
    test_password = "Password123"
    test_full_name = "Test User"

    # Sign up the user
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": test_email,
            "password": test_password,
            "full_name": test_full_name,
        },
        timeout=TIMEOUT,
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"

    # Obtain access token
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": test_email,
            "password": test_password,
        },
        timeout=TIMEOUT,
    )
    assert token_resp.status_code == 200, f"Token request failed: {token_resp.text}"
    token_data = token_resp.json()
    assert "access_token" in token_data, "Token response missing access_token"

    return token_data["access_token"]


def test_user_profile_update_rejects_invalid_email(auth_token):
    """
    Test that updating the user profile with an invalid email format
    results in a 422 Validation Error response.
    """
    headers = {"Authorization": f"Bearer {auth_token}"}
    payload = {"email": "invalid@"}  # deliberately malformed email

    resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        json=payload,
        headers=headers,
        timeout=TIMEOUT,
    )

    # The specification documents a 422 response for validation errors.
    assert resp.status_code == 422, (
        f"Expected 422 for invalid email, got {resp.status_code}: {resp.text}"
    )

    # Optional: verify that the response contains a validation error detail.
    # This is not strictly required by the requirement but provides stronger evidence.
    json_resp = resp.json()
    assert "detail" in json_resp, "Response missing 'detail' key for validation error"
    # The 'detail' field should be a list of validation errors; we check that at least one error mentions the email field.
    email_error_found = any(
        any("email" in err.get("loc", []) for err in json_resp["detail"])
        for _ in [0]
    )
    assert email_error_found, "Validation error does not reference the email field"
