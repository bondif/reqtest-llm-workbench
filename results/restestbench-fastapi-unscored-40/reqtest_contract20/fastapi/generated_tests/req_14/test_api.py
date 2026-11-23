import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_superuser_token_and_test_token():
    """
    Authenticate as a superuser using the provided credentials, obtain an access token,
    and use that token to call the test token endpoint. Verify that the response
    status code is 200 and that the JSON contains the field 'email' with the
    expected value 'admin@example.com'.
    """
    # Step 1: Obtain access token
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    token_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    token_resp = requests.post(
        token_url,
        data=token_payload,
        timeout=TIMEOUT,
    )
    assert token_resp.status_code == 200, f"Token request failed: {token_resp.status_code} {token_resp.text}"
    token_json = token_resp.json()
    assert "access_token" in token_json, "Token response missing 'access_token' field"
    access_token = token_json["access_token"]

    # Step 2: Call test token endpoint with the obtained token
    test_token_url = f"{BASE_URL}/api/v1/login/test-token"
    headers = {"Authorization": f"Bearer {access_token}"}
    test_resp = requests.post(
        test_token_url,
        headers=headers,
        timeout=TIMEOUT,
    )
    assert test_resp.status_code == 200, f"Test token request failed: {test_resp.status_code} {test_resp.text}"
    test_json = test_resp.json()
    assert "email" in test_json, "Test token response missing 'email' field"
    assert test_json["email"] == "admin@example.com", (
        f"Expected email 'admin@example.com', got '{test_json['email']}'"
    )
    # The OpenAPI spec requires 'id' as well, but the requirement only asks for 'email'.
    # If needed, uncomment the following line to also assert the presence of 'id':
    # assert "id" in test_json, "Test token response missing 'id' field"
