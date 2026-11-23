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

def test_superuser_profile():
    """
    Test that a superuser can authenticate and retrieve their profile.
    """
    # 1. Authenticate as superuser
    token = get_access_token("admin@example.com", "password123")
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Retrieve the 'me' resource
    me_url = f"{BASE_URL}/api/v1/users/me"
    me_response = requests.get(me_url, headers=headers, timeout=20)

    # 3. Assertions
    assert me_response.status_code == 200, f"Unexpected status code: {me_response.status_code}"
    assert me_response.content, "Response body is empty"

    me_json = me_response.json()
    # Basic structure check
    required_keys = {"email", "is_active", "is_superuser", "id"}
    assert required_keys.issubset(me_json.keys()), f"Missing keys in response: {required_keys - me_json.keys()}"

    # Validate values
    assert me_json["is_active"] is True, "Superuser is not active"
    assert me_json["is_superuser"] is True, "User is not marked as superuser"
    assert me_json["email"] == "admin@example.com", f"Email mismatch: {me_json['email']}"

    # Optional: print the user ID for debugging
    print(f"Superuser ID: {me_json['id']}")
