import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_access_token(username: str, password: str) -> str:
    """
    Helper to obtain an OAuth2 access token for the given credentials.
    """
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": username,
        "password": password,
        "scope": "",
    }
    response = requests.post(url, data=data, timeout=20)
    response.raise_for_status()
    token_data = response.json()
    return token_data["access_token"]

@pytest.fixture(scope="module")
def superuser_token():
    """
    Fixture that logs in as the superuser and returns a valid access token.
    """
    return get_access_token("admin@example.com", "password123")

def test_superuser_profile(superuser_token):
    """
    Test that the superuser can retrieve their own profile and that the
    returned data matches expectations.
    """
    # Retrieve the "me" resource
    url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {superuser_token}"}
    response = requests.get(url, headers=headers, timeout=20)

    # Basic response checks
    assert response.status_code == 200, f"Unexpected status code: {response.status_code}"
    assert response.content, "Response body is empty"

    # Parse JSON and validate fields
    data = response.json()
    assert isinstance(data, dict), "Response JSON is not an object"

    # Required keys
    for key in ("email", "is_active", "is_superuser"):
        assert key in data, f"Missing key '{key}' in response"

    # Specific value checks
    assert data["email"] == "admin@example.com", f"Email mismatch: {data['email']}"
    assert data["is_active"] is True, f"is_active is not True: {data['is_active']}"
    assert data["is_superuser"] is True, f"is_superuser is not True: {data['is_superuser']}"
