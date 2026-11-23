import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_admin_login_and_token():
    """
    Test that an admin can log in and receive a valid access token,
    and that the token can be used to access a protected endpoint.
    """
    # 1. Login to obtain token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(
        login_url,
        data=login_payload,
        timeout=20,
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    token_data = login_response.json()
    assert "access_token" in token_data, "Response missing 'access_token'"
    assert isinstance(token_data["access_token"], str) and token_data["access_token"], "Invalid access token"
    assert token_data.get("token_type", "bearer") == "bearer", "Unexpected token type"

    access_token = token_data["access_token"]

    # 2. Use token to access a protected endpoint
    test_token_url = f"{BASE_URL}/api/v1/login/test-token"
    headers = {"Authorization": f"Bearer {access_token}"}
    test_token_response = requests.post(
        test_token_url,
        headers=headers,
        timeout=20,
    )
    assert test_token_response.status_code == 200, f"Token test failed: {test_token_response.text}"
    user_data = test_token_response.json()
    assert "email" in user_data, "Response missing 'email'"
    assert user_data["email"] == "admin@example.com", "Token does not belong to admin user"
    assert "id" in user_data, "Response missing 'id'"
