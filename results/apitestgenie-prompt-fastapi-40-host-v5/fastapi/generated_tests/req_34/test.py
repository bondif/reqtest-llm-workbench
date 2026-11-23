import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def generate_random_user():
    """Create a random email, password, and full name."""
    random_id = uuid.uuid4().hex
    email = f"{random_id}@example.com"
    password = f"Passw0rd!{random_id[:4]}"  # simple deterministic password
    full_name = f"User {random_id[:6]}"
    return email, password, full_name

@pytest.mark.timeout(30)
def test_user_registration_and_login():
    # Generate random user data
    email, password, full_name = generate_random_user()

    # 1. Register the user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }
    signup_resp = requests.post(signup_url, json=signup_payload, timeout=20)
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert signup_data.get("email") == email, "Email mismatch after signup"
    assert signup_data.get("full_name") == full_name, "Full name mismatch after signup"

    # 2. Login with the newly created credentials
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "grant_type": "password",
        "username": email,
        "password": password
    }
    login_resp = requests.post(login_url, data=login_payload, timeout=20)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_data = login_resp.json()
    assert "access_token" in login_data, "Access token not returned"
    assert login_data.get("token_type") == "bearer", "Unexpected token type"

    # Optional: Verify the token works by accessing a protected endpoint
    me_url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {login_data['access_token']}"}
    me_resp = requests.get(me_url, headers=headers, timeout=20)
    assert me_resp.status_code == 200, f"Accessing /me failed: {me_resp.text}"
    me_data = me_resp.json()
    assert me_data.get("email") == email, "Logged in user email mismatch"
