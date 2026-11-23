import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
TEST_TOKEN_URL = f"{BASE_URL}/api/v1/login/test-token"

ADMIN_CREDENTIALS = {
    "username": "admin@example.com",
    "password": "password123",
    "grant_type": "password",
}

TIMEOUT = 20  # seconds


def test_superuser_token_flow():
    """
    Test that a superuser can obtain an access token and use it to call the test token endpoint.
    """

    # 1. Authenticate as superuser to obtain an access token
    login_response = requests.post(
        LOGIN_URL,
        data=ADMIN_CREDENTIALS,
        timeout=TIMEOUT,
    )
    assert login_response.status_code == 200, (
        f"Login failed with status {login_response.status_code}: {login_response.text}"
    )

    login_json = login_response.json()
    assert isinstance(login_json, dict), "Login response is not JSON object"

    # Expected fields from the Token schema
    assert "access_token" in login_json, "Login response missing 'access_token'"
    assert "token_type" in login_json, "Login response missing 'token_type'"

    access_token = login_json["access_token"]
    token_type = login_json["token_type"]

    # Basic checks on the token fields
    assert isinstance(access_token, str) and access_token, "access_token is not a non-empty string"
    assert isinstance(token_type, str), "token_type is not a string"

    # 2. Use the access token to call the test token endpoint
    headers = {"Authorization": f"Bearer {access_token}"}
    test_token_response = requests.post(
        TEST_TOKEN_URL,
        headers=headers,
        timeout=TIMEOUT,
    )
    assert test_token_response.status_code == 200, (
        f"Test token endpoint returned status {test_token_response.status_code}: {test_token_response.text}"
    )

    test_token_json = test_token_response.json()
    assert isinstance(test_token_json, dict), "Test token response is not JSON object"

    # The UserPublic schema requires 'email' and 'id'; we only assert the required field
    assert "email" in test_token_json, "Test token response missing 'email' field"
    email = test_token_json["email"]
    assert isinstance(email, str), "email field is not a string"
    assert email == "admin@example.com", f"Expected email 'admin@example.com', got '{email}'"

    # Optional: ensure the response contains an 'id' field if present
    # (not asserted because it's not required by the test requirement)
    # if "id" in test_token_json:
    #     assert isinstance(test_token_json["id"], str), "id field is not a string"

    # Uncertainty note: The token_type is expected to be 'bearer' by default, but the spec does not
    # require it to be that value. Therefore we only assert that it is a string.
