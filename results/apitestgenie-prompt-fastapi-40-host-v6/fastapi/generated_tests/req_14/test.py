import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_superuser_token_and_test_token():
    """
    Test that a superuser can obtain an access token and use it to call the test-token endpoint.
    """
    # Step 1: Obtain access token
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    token_payload = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password",
        "scope": "",
    }
    token_response = requests.post(token_url, data=token_payload, timeout=20)
    assert token_response.status_code == 200, f"Token request failed: {token_response.text}"
    token_data = token_response.json()
    assert "access_token" in token_data, "access_token missing in token response"
    access_token = token_data["access_token"]

    # Step 2: Call test-token endpoint with the obtained token
    test_token_url = f"{BASE_URL}/api/v1/login/test-token"
    headers = {"Authorization": f"Bearer {access_token}"}
    test_response = requests.post(test_token_url, headers=headers, timeout=20)
    assert test_response.status_code == 200, f"Test-token request failed: {test_response.text}"
    user_data = test_response.json()

    # Step 3: Verify the response contains the expected email
    assert "email" in user_data, "email field missing in test-token response"
    assert user_data["email"] == "admin@example.com", (
        f"Expected email 'admin@example.com', got '{user_data['email']}'"
    )
