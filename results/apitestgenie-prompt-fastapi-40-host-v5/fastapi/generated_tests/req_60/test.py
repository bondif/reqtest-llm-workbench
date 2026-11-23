import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def register_user(email: str, password: str) -> requests.Response:
    """Attempt to register a user. Duplicate registrations return 422, which is ignored."""
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {"email": email, "password": password}
    resp = requests.post(url, json=payload, timeout=20)
    if resp.status_code not in (200, 422):
        resp.raise_for_status()
    return resp

def get_token(email: str, password: str) -> str:
    """Obtain an OAuth2 access token for the given credentials."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
        "scope": "",
    }
    resp = requests.post(url, data=data, timeout=20)
    resp.raise_for_status()
    return resp.json()["access_token"]

@pytest.mark.timeout(30)
def test_invalid_uuid_item_access():
    email = "test60@example.com"
    password = "validpass123"

    # 1. Register the user (ignore duplicate error)
    register_user(email, password)

    # 2. Log in to obtain a token
    token = get_token(email, password)

    # 3. Attempt to GET an item with an invalid UUID
    url = f"{BASE_URL}/api/v1/items/not-a-uuid"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(url, headers=headers, timeout=20)

    # 4. Verify that the API returns a 422 validation error
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}"
