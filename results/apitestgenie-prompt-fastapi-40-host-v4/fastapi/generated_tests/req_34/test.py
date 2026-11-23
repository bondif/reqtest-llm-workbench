import string
import random
import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def random_string(length=8):
    return "".join(random.choices(string.ascii_lowercase, k=length))

def random_email():
    return f"{random_string(6)}@example.com"

def random_password():
    # Ensure length between 8 and 12 for simplicity
    return random_string(10)

def random_full_name():
    first = random_string(5).capitalize()
    last = random_string(7).capitalize()
    return f"{first} {last}"

@pytest.fixture(scope="module")
def user_credentials():
    """Generate a unique set of credentials for the test."""
    return {
        "email": random_email(),
        "password": random_password(),
        "full_name": random_full_name(),
    }

def test_user_registration_and_login(user_credentials):
    # 1. Register the user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": user_credentials["email"],
        "password": user_credentials["password"],
        "full_name": user_credentials["full_name"],
    }
    signup_resp = requests.post(signup_url, json=signup_payload, timeout=20)
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert signup_data["email"] == user_credentials["email"], "Email mismatch after signup"
    assert signup_data["full_name"] == user_credentials["full_name"], "Full name mismatch after signup"

    # 2. Login with the same credentials
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": user_credentials["email"],
        "password": user_credentials["password"],
    }
    login_resp = requests.post(login_url, data=login_payload, timeout=20)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token_data = login_resp.json()
    assert "access_token" in token_data, "Access token not returned"
    assert token_data["token_type"] == "bearer", "Unexpected token type"

    # 3. (Optional) Verify the token works by accessing a protected endpoint
    me_url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {token_data['access_token']}"}
    me_resp = requests.get(me_url, headers=headers, timeout=20)
    assert me_resp.status_code == 200, f"Accessing /me failed: {me_resp.text}"
    me_data = me_resp.json()
    assert me_data["email"] == user_credentials["email"], "Email mismatch on /me endpoint"
