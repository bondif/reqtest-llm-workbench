import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

@pytest.fixture(scope="module")
def user_credentials():
    """Generate unique test credentials."""
    test_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    test_password = "TestPass123"
    return {"email": test_email, "password": test_password, "full_name": "Test User"}

def test_user_registration_and_profile(user_credentials):
    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": user_credentials["email"],
        "password": user_credentials["password"],
        "full_name": user_credentials["full_name"],
    }
    signup_resp = requests.post(signup_url, json=signup_payload, timeout=20)
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert signup_data["email"] == user_credentials["email"]
    assert "id" in signup_data

    # 2. Obtain access token
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    token_payload = {
        "grant_type": "password",
        "username": user_credentials["email"],
        "password": user_credentials["password"],
    }
    token_resp = requests.post(token_url, data=token_payload, timeout=20)
    assert token_resp.status_code == 200, f"Token request failed: {token_resp.text}"
    token_data = token_resp.json()
    assert "access_token" in token_data and token_data["access_token"], "Missing access token"
    assert token_data.get("token_type", "").lower() == "bearer", "Token type is not bearer"

    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # 3. Retrieve current user profile
    me_url = f"{BASE_URL}/api/v1/users/me"
    me_resp = requests.get(me_url, headers=headers, timeout=20)
    assert me_resp.status_code == 200, f"Get current user failed: {me_resp.text}"
    me_data = me_resp.json()

    # Verify response body is non‑empty
    assert me_data, "Response body is empty"

    # Verify required fields
    assert me_data.get("email") == user_credentials["email"], "Email mismatch"
    assert me_data.get("is_active") is True, "is_active should be True"
    assert me_data.get("is_superuser") is False, "is_superuser should be False"
    assert "id" in me_data, "Missing user id"

    # Validate that the id is a valid UUID
    try:
        uuid_obj = uuid.UUID(me_data["id"])
    except ValueError:
        pytest.fail(f"Invalid UUID for user id: {me_data['id']}")

    # Optional cleanup: delete the test user (uncomment if desired)
    # delete_url = f"{BASE_URL}/api/v1/users/me"
    # delete_resp = requests.delete(delete_url, headers=headers, timeout=20)
    # assert delete_resp.status_code == 200, f"Cleanup delete failed: {delete_resp.text}"
