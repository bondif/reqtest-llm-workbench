import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_incorrect_login_after_signup():
    """
    1. Register a new user with a unique email.
    2. Attempt to log in using the registered email but an incorrect password.
    3. Assert that the response status code is 400 and the detail message is
       'Incorrect email or password'.
    """
    # Step 1: Create a unique user
    unique_email = f"user_{uuid.uuid4().hex[:8]}@example.com"
    signup_payload = {
        "email": unique_email,
        "password": "Password123",
        "full_name": "Test User"
    }
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=20
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"

    # Step 2: Attempt login with wrong password
    login_payload = {
        "grant_type": "password",
        "username": unique_email,
        "password": "WrongPassword",
        "scope": "",
        "client_id": None,
        "client_secret": None
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
        timeout=20
    )

    # Step 3: Validate error response
    assert login_resp.status_code == 400, (
        f"Expected 400, got {login_resp.status_code}: {login_resp.text}"
    )
    json_resp = login_resp.json()
    assert "detail" in json_resp, "Response JSON missing 'detail' field"
    assert json_resp["detail"] == "Incorrect email or password", (
        f"Unexpected error message: {json_resp['detail']}"
    )
