import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
SIGNUP_ENDPOINT = f"{BASE_URL}/api/v1/users/signup"
LOGIN_ENDPOINT = f"{BASE_URL}/api/v1/login/access-token"
ITEMS_ENDPOINT = f"{BASE_URL}/api/v1/items/not-a-uuid"

@pytest.fixture(scope="module")
def user_credentials():
    return {
        "email": "test60@example.com",
        "password": "validpass123",
    }

def test_invalid_uuid_item_access(user_credentials):
    # 1. Register a new user
    signup_payload = {
        "email": user_credentials["email"],
        "password": user_credentials["password"],
    }
    signup_resp = requests.post(
        SIGNUP_ENDPOINT,
        json=signup_payload,
        timeout=20,
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert signup_data.get("email") == user_credentials["email"], (
        f"Signup response email mismatch: {signup_data}"
    )

    # 2. Login to obtain access token
    login_payload = {
        "grant_type": "password",
        "username": user_credentials["email"],
        "password": user_credentials["password"],
    }
    login_resp = requests.post(
        LOGIN_ENDPOINT,
        data=login_payload,
        timeout=20,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_data = login_resp.json()
    access_token = login_data.get("access_token")
    assert access_token, "Access token not found in login response"

    # 3. Attempt to GET an item with an invalid UUID
    headers = {"Authorization": f"Bearer {access_token}"}
    item_resp = requests.get(
        ITEMS_ENDPOINT,
        headers=headers,
        timeout=20,
    )
    # Expected behavior: validation error due to invalid UUID format
    assert item_resp.status_code == 422, (
        f"Expected 422 for invalid UUID, got {item_resp.status_code}: {item_resp.text}"
    )
    # The response body should conform to HTTPValidationError schema
    item_data = item_resp.json()
    assert isinstance(item_data, dict), "Response is not a JSON object"
    assert "detail" in item_data, "Validation error detail missing in response"
    assert isinstance(item_data["detail"], list), "Detail should be a list"
    # Each validation error should contain 'loc', 'msg', and 'type'
    for err in item_data["detail"]:
        assert isinstance(err, dict), "Validation error item is not a dict"
        assert set(err.keys()) == {"loc", "msg", "type"}, (
            f"Unexpected keys in validation error: {err}"
        )
        assert isinstance(err["loc"], list), "loc should be a list"
        assert isinstance(err["msg"], str), "msg should be a string"
        assert isinstance(err["type"], str), "type should be a string"
