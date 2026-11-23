import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def generate_random_user():
    """Generate a random email, password, and full name."""
    unique_id = uuid.uuid4().hex
    email = f"{unique_id}@example.com"
    password = f"Passw0rd!{unique_id[:4]}"  # simple deterministic password
    full_name = f"User {unique_id[:6]}"
    return email, password, full_name

@pytest.mark.integration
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
    assert signup_data.get("email") == email, "Email mismatch in signup response"
    assert signup_data.get("full_name") == full_name, "Full name mismatch in signup response"

    # 2. Login with the same credentials
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "grant_type": "password",
        "username": email,
        "password": password,
        "scope": "",
        "client_id": "",
        "client_secret": ""
    }
    login_resp = requests.post(
        login_url,
        data=login_payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=20
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_data = login_resp.json()
    assert "access_token" in login_data, "Access token not returned"
    assert login_data.get("token_type") == "bearer", "Unexpected token type"
