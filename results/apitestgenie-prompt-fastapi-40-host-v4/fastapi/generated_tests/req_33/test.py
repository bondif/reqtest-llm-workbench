import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def get_superuser_token():
    """
    Authenticate as the superuser and return the access token.
    """
    url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    # OAuth2 token endpoint expects form-encoded data
    response = requests.post(url, data=payload, timeout=20)
    assert response.status_code == 200, f"Token request failed: {response.text}"
    token_data = response.json()
    assert "access_token" in token_data, "Token response missing 'access_token'"
    return token_data["access_token"]

def test_superuser_cannot_set_same_password():
    """
    Verify that updating the superuser's password to the same value as the current one
    results in a 400 error with the expected detail message.
    """
    token = get_superuser_token()
    headers = {"Authorization": f"Bearer {token}"}

    url = f"{BASE_URL}/api/v1/users/me/password"
    payload = {
        "current_password": "password123",
        "new_password": "password123",
    }

    response = requests.patch(url, json=payload, headers=headers, timeout=20)

    # Expect a 400 Bad Request
    assert response.status_code == 400, (
        f"Expected status 400, got {response.status_code}: {response.text}"
    )

    # The response body should contain a 'detail' field with the specific message
    json_body = response.json()
    assert "detail" in json_body, "Response JSON missing 'detail' field"
    expected_detail = "New password cannot be the same as the current one"
    assert json_body["detail"] == expected_detail, (
        f"Expected detail '{expected_detail}', got '{json_body['detail']}'"
    )
