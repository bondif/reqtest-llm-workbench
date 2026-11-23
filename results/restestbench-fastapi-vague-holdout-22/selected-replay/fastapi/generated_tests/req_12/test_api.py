import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_admin_login_returns_valid_token():
    """
    Confirm that logging in with admin@example.com and password123 returns a
    non‑empty access token and that the token can be used to access a protected
    endpoint.  The test will fail if the service does not return a 200 status
    code, if the JSON payload is missing the expected fields, or if the token
    cannot be used to authenticate a subsequent request.
    """
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
        "scope": "",
    }

    try:
        response = requests.post(login_url, data=data, timeout=20)
    except requests.exceptions.RequestException as exc:
        pytest.fail(f"Login request failed: {exc}")

    assert response.status_code == 200, f"Expected 200 OK, got {response.status_code}"

    try:
        token_payload = response.json()
    except ValueError:
        pytest.fail("Login response is not valid JSON")

    # Assert that the response contains an access token
    assert "access_token" in token_payload, "Response JSON missing 'access_token'"
    access_token = token_payload["access_token"]
    assert isinstance(access_token, str) and access_token, "access_token is empty or not a string"

    # Optional: verify the token type is 'bearer'
    assert "token_type" in token_payload, "Response JSON missing 'token_type'"
    assert token_payload["token_type"] == "bearer", (
        f"Expected token_type 'bearer', got {token_payload['token_type']}"
    )

    # Use the token to access a protected endpoint to confirm it is valid
    protected_url = f"{BASE_URL}/api/v1/login/test-token"
    headers = {"Authorization": f"Bearer {access_token}"}

    try:
        protected_response = requests.post(protected_url, headers=headers, timeout=20)
    except requests.exceptions.RequestException as exc:
        pytest.fail(f"Protected endpoint request failed: {exc}")

    assert protected_response.status_code == 200, (
        f"Expected 200 OK for protected endpoint, got {protected_response.status_code}"
    )

    try:
        user_info = protected_response.json()
    except ValueError:
        pytest.fail("Protected endpoint response is not valid JSON")

    # The protected endpoint returns a UserPublic object; verify the email field
    assert "email" in user_info, "Protected endpoint response missing 'email'"
    assert user_info["email"] == "admin@example.com", (
        f"Expected email 'admin@example.com', got {user_info.get('email')}"
    )
