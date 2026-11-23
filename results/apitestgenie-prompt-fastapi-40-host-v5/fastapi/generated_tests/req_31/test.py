import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def _get_token(username: str, password: str) -> str:
    """Obtain an OAuth2 access token for the given credentials."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": username,
        "password": password,
    }
    resp = requests.post(url, data=data, timeout=20)
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    return resp.json()["access_token"]

def test_change_password_with_incorrect_current():
    """
    Verify that attempting to change the password with an incorrect current
    password returns 400 and the expected error detail.
    """
    # 1. Sign in as admin to get a token
    token = _get_token("admin@example.com", "password123")

    # 2. Prepare a random password that is not the real one
    random_pw = uuid.uuid4().hex[:12]  # 12‑character random string

    # 3. Attempt to update the password using the random string for both fields
    url = f"{BASE_URL}/api/v1/users/me/password"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"current_password": random_pw, "new_password": random_pw}
    resp = requests.patch(url, json=payload, headers=headers, timeout=20)

    # 4. Assert the response status and detail message
    assert resp.status_code == 400, f"Expected 400, got {resp.status_code}"
    json_resp = resp.json()
    assert "detail" in json_resp, "Response missing 'detail' field"
    assert json_resp["detail"] == "Incorrect password", (
        f"Unexpected detail message: {json_resp['detail']}"
    )
