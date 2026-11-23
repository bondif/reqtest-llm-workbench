import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.timeout(30)
def test_password_update_validation_error():
    """
    Test that updating the password with a new password longer than the allowed
    maximum length results in a 422 validation error.
    """
    # 1. Register the user (ignore if already exists)
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test51@example.com",
        "password": "oldpass123",
        "full_name": "Test User 51"
    }
    signup_resp = requests.post(signup_url, json=signup_payload, timeout=20)
    if signup_resp.status_code == 422:
        # Likely the user already exists; proceed to login
        pass
    elif signup_resp.status_code != 200:
        pytest.fail(f"Signup failed with status {signup_resp.status_code}: {signup_resp.text}")

    # 2. Log in to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "test51@example.com",
        "password": "oldpass123",
        "grant_type": "password"
    }
    login_resp = requests.post(login_url, data=login_payload, timeout=20)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token = login_resp.json().get("access_token")
    assert token, "No access token received"

    # 3. Attempt to update the password with an overly long new password
    patch_url = f"{BASE_URL}/api/v1/users/me/password"
    long_password = "a" * 129  # 129 characters, exceeding the maxLength of 40
    patch_payload = {
        "current_password": "oldpass123",
        "new_password": long_password
    }
    headers = {"Authorization": f"Bearer {token}"}
    patch_resp = requests.patch(patch_url, json=patch_payload, headers=headers, timeout=20)

    # 4. Verify that the response status is 422 (validation error)
    assert patch_resp.status_code == 422, (
        f"Expected 422, got {patch_resp.status_code}: {patch_resp.text}"
    )
    # Optional: check that the response contains validation details
    resp_json = patch_resp.json()
    assert "detail" in resp_json, "Response missing 'detail' field"
    assert isinstance(resp_json["detail"], list), "'detail' should be a list"
