import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def _get_access_token() -> str:
    """Retrieve an OAuth2 access token using the admin credentials."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {"username": "admin@example.com", "password": "password123"}
    resp = requests.post(url, data=data, timeout=20)
    resp.raise_for_status()
    return resp.json()["access_token"]

def test_get_user_by_invalid_uuid_rejects():
    """
    Verify that requesting a user with an invalid UUID format results in a 422 Validation Error.
    """
    token = _get_access_token()
    headers = {"Authorization": f"Bearer {token}"}
    invalid_user_id = "not-a-uuid"
    url = f"{BASE_URL}/api/v1/users/{invalid_user_id}"
    resp = requests.get(url, headers=headers, timeout=20)
    assert resp.status_code == 422, f"Expected 422 for invalid UUID, got {resp.status_code}"
