import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_admin_token():
    """Obtain an OAuth2 access token for the built‑in admin user."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password",
    }
    response = requests.post(url, data=data, timeout=20)
    response.raise_for_status()
    return response.json()["access_token"]

@pytest.mark.parametrize("random_password", [str(uuid.uuid4())])
def test_admin_password_change_incorrect(random_password):
    """
    Verify that attempting to change the admin password with an incorrect
    current password returns 400 and the correct error message.
    """
    token = get_admin_token()
    url = f"{BASE_URL}/api/v1/users/me/password"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "current_password": random_password,
        "new_password": random_password,
    }
    response = requests.patch(url, json=payload, headers=headers, timeout=20)

    # The API should reject the request because the current password is wrong.
    assert response.status_code == 400, f"Expected 400, got {response.status_code}"
    json_body = response.json()
    # The spec may return a simple string or a dict; handle both.
    detail = json_body.get("detail") if isinstance(json_body, dict) else json_body
    assert detail == "Incorrect password", f"Unexpected detail message: {detail}"
