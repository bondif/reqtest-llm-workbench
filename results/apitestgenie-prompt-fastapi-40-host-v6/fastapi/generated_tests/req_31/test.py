import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_access_token(username: str, password: str) -> str:
    """Obtain an OAuth2 access token using the login endpoint."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "username": username,
        "password": password,
        "grant_type": "password",
    }
    response = requests.post(url, data=data, timeout=20)
    assert response.status_code == 200, f"Login failed: {response.text}"
    token_data = response.json()
    return token_data["access_token"]

def test_change_password_with_incorrect_current():
    """
    Verify that attempting to change the password with an incorrect current password
    results in a 400 response and the correct error message.
    """
    # Step 1: Log in as admin to get a token
    token = get_access_token("admin@example.com", "password123")

    # Step 2: Prepare a random string that is not the real password
    random_password = uuid.uuid4().hex[:12]  # 12‑char random string

    # Step 3: Attempt to update the password using the same random string for both fields
    url = f"{BASE_URL}/api/v1/users/me/password"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "current_password": random_password,
        "new_password": random_password,
    }
    response = requests.patch(url, json=payload, headers=headers, timeout=20)

    # Step 4: Assert the response status and error detail
    assert response.status_code == 400, f"Expected 400, got {response.status_code}: {response.text}"
    resp_json = response.json()
    # The API is expected to return {"detail": "Incorrect password"}
    assert resp_json.get("detail") == "Incorrect password", (
        f"Unexpected error detail: {resp_json}"
    )
