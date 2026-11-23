import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def test_update_user_full_name():
    """
    Test that a new user can be registered, a superuser can authenticate,
    and the superuser can update the new user's full_name. The update
    response and a subsequent GET request should reflect the new full_name.
    """
    # Generate unique test data
    test_email = f"{uuid.uuid4()}@example.com"
    test_password = f"Pass{uuid.uuid4().hex[:8]}!"

    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": test_email,
        "password": test_password
    }
    signup_resp = requests.post(
        signup_url,
        json=signup_payload,
        headers={"Content-Type": "application/json"},
        timeout=TIMEOUT
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert "id" in signup_data, "Signup response missing 'id'"
    user_id = signup_data["id"]

    # 2. Authenticate as superuser to obtain access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_resp = requests.post(
        login_url,
        data=login_payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=TIMEOUT
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_data = login_resp.json()
    assert "access_token" in login_data, "Login response missing 'access_token'"
    token = login_data["access_token"]
    auth_header = {"Authorization": f"Bearer {token}"}

    # 3. Update the registered user by id to set full_name
    update_url = f"{BASE_URL}/api/v1/users/{user_id}"
    update_payload = {"full_name": "Updated_full_name"}
    update_resp = requests.patch(
        update_url,
        json=update_payload,
        headers={**auth_header, "Content-Type": "application/json"},
        timeout=TIMEOUT
    )
    assert update_resp.status_code == 200, f"Update failed: {update_resp.text}"
    update_data = update_resp.json()
    assert update_data.get("full_name") == "Updated_full_name", (
        f"Updated full_name mismatch: {update_data.get('full_name')}"
    )
    # Ensure the returned id matches the updated user id
    assert update_data.get("id") == user_id, (
        f"Returned id {update_data.get('id')} does not match expected {user_id}"
    )

    # 4. Re-fetch the user by id to verify the update persisted
    get_url = f"{BASE_URL}/api/v1/users/{user_id}"
    get_resp = requests.get(
        get_url,
        headers=auth_header,
        timeout=TIMEOUT
    )
    assert get_resp.status_code == 200, f"Get user failed: {get_resp.text}"
    get_data = get_resp.json()
    assert get_data.get("full_name") == "Updated_full_name", (
        f"Persisted full_name mismatch: {get_data.get('full_name')}"
    )
    # Verify that the email remains unchanged
    assert get_data.get("email") == test_email, (
        f"Email changed after update: {get_data.get('email')}"
    )
    # Verify that the id remains unchanged
    assert get_data.get("id") == user_id, (
        f"ID changed after update: {get_data.get('id')}"
    )
    # Optional: verify that the user is active (not required by spec, but typical)
    # assert get_data.get("is_active") is True, "User is not active after update"
    # Optional: verify that the user is not a superuser (not required by spec)
    # assert get_data.get("is_superuser") is False, "User became superuser after update"
    # Note: The OpenAPI spec does not mandate checking is_active or is_superuser,
    # so these assertions are commented out to avoid asserting undocumented behavior.
