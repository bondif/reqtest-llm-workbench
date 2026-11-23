import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_login_returns_valid_token():
    """
    Confirm that logging in with the admin credentials returns a non‑empty access token
    and that the token can be used to authenticate a protected endpoint.
    """
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }

    # Perform the login request
    login_resp = requests.post(login_url, data=login_payload, timeout=20)
    assert login_resp.status_code == 200, (
        f"Login failed with status {login_resp.status_code}: {login_resp.text}"
    )

    login_json = login_resp.json()
    assert "access_token" in login_json, "Response missing 'access_token'"
    access_token = login_json["access_token"]
    assert isinstance(access_token, str) and access_token, (
        "access_token is not a non‑empty string"
    )

    assert "token_type" in login_json, "Response missing 'token_type'"
    token_type = login_json["token_type"]
    assert isinstance(token_type, str) and token_type, (
        "token_type is not a non‑empty string"
    )

    # Use the token to call a protected endpoint
    test_token_url = f"{BASE_URL}/api/v1/login/test-token"
    headers = {"Authorization": f"Bearer {access_token}"}
    test_resp = requests.post(test_token_url, headers=headers, timeout=20)
    assert test_resp.status_code == 200, (
        f"Test token endpoint failed with status {test_resp.status_code}: {test_resp.text}"
    )

    test_json = test_resp.json()
    assert "email" in test_json, "Test token response missing 'email'"
    assert "id" in test_json, "Test token response missing 'id'"

    # The email returned should match the credentials used for login
    assert test_json["email"] == "admin@example.com", (
        f"Token belongs to wrong user: {test_json['email']}"
    )

    # The id should be a non‑empty string (UUID format is implied by the spec)
    assert isinstance(test_json["id"], str) and test_json["id"], (
        "id is not a non‑empty string"
    )
