import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_access_token(username: str, password: str) -> str:
    """
    Obtain an OAuth2 access token for the given user credentials.
    """
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": username,
        "password": password,
    }
    resp = requests.post(url, data=data, timeout=20)
    resp.raise_for_status()
    return resp.json()["access_token"]

def test_update_password_same_as_current():
    """
    Verify that attempting to update the authenticated user's password to the same
    value as the current password results in a 400 response with the expected
    detail message.
    """
    # Authenticate as the superuser
    token = get_access_token("admin@example.com", "password123")

    # Prepare the request to update own password
    url = f"{BASE_URL}/api/v1/users/me/password"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"current_password": "password123", "new_password": "password123"}

    # Send the PATCH request
    resp = requests.patch(url, json=payload, headers=headers, timeout=20)

    # Assert the status code is 400 as required
    assert resp.status_code == 400, f"Expected status 400, got {resp.status_code}"

    # Assert the response JSON contains the expected detail message
    json_resp = resp.json()
    assert "detail" in json_resp, "Response JSON missing 'detail' field"
    assert (
        json_resp["detail"] == "New password cannot be the same as the current one"
    ), f"Unexpected detail message: {json_resp.get('detail')}"

    # Ensure the response is JSON
    assert resp.headers.get("Content-Type", "").startswith(
        "application/json"
    ), f"Unexpected Content-Type: {resp.headers.get('Content-Type')}"
