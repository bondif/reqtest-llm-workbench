import pytest
import requests

BASE_URL = "http://127.0.0.1:5000"

# Unique test data for this test case
TEST_EMAIL = "testuser@example.com"
TEST_PASSWORD = "SecureP@ss123"

def test_user_registration_and_login():
    """
    Test that a user can register and then log in, receiving an access token.
    """
    # 1. Register the user
    register_url = f"{BASE_URL}/users/register"
    register_payload = {"email": TEST_EMAIL, "password": TEST_PASSWORD}
    register_response = requests.post(
        register_url, json=register_payload, timeout=20
    )
    # Assert that registration succeeded with a 200 OK response
    assert register_response.status_code == 200, (
        f"Expected 200 OK on registration, got {register_response.status_code}"
    )

    # 2. Log in with the same credentials
    login_url = f"{BASE_URL}/users/login"
    login_payload = {"email": TEST_EMAIL, "password": TEST_PASSWORD}
    login_response = requests.post(
        login_url, json=login_payload, timeout=20
    )
    # Assert that login succeeded with a 200 OK response
    assert login_response.status_code == 200, (
        f"Expected 200 OK on login, got {login_response.status_code}"
    )

    # Parse the JSON response
    try:
        login_data = login_response.json()
    except ValueError:
        pytest.fail("Login response is not valid JSON")

    # Assert that the response contains an access token
    assert "accessToken" in login_data, "Login response missing 'accessToken' field"
    token = login_data["accessToken"]
    assert isinstance(token, str) and token, "Access token is not a non-empty string"

    # Optional: verify the token type if the service returns it
    if "tokenType" in login_data:
        assert login_data["tokenType"] == "Bearer", (
            f"Expected tokenType 'Bearer', got {login_data['tokenType']}"
        )
