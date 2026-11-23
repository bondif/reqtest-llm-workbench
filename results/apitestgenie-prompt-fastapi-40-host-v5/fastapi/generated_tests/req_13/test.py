import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.fixture(scope="module")
def new_user():
    """
    Register a new user and return the user data.
    """
    unique_email = f"user_{uuid.uuid4().hex[:8]}@example.com"
    payload = {
        "email": unique_email,
        "password": "Password123",
        "full_name": "Test User"
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload,
        timeout=20
    )
    resp.raise_for_status()  # Ensure signup succeeded
    return resp.json()

def test_incorrect_password_login(new_user):
    """
    Attempt to obtain an access token with the registered email but an incorrect password.
    Expect a 400 status code and the detail message 'Incorrect email or password'.
    """
    login_payload = {
        "grant_type": "password",
        "username": new_user["email"],
        "password": "WrongPassword",
        "scope": "",
        "client_id": None,
        "client_secret": None
    }
    # requests expects form data; None values are omitted automatically
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
        timeout=20
    )
    assert resp.status_code == 400, f"Expected 400, got {resp.status_code}"
    json_resp = resp.json()
    assert "detail" in json_resp, "Response JSON missing 'detail' key"
    assert json_resp["detail"] == "Incorrect email or password", (
        f"Unexpected detail message: {json_resp['detail']}"
    )
