import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_item_description_length_validation():
    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {"email": "test55@example.com", "password": "validpass123"}
    resp = requests.post(signup_url, json=signup_payload, timeout=20)
    assert resp.status_code == 200, f"Signup failed: {resp.status_code} {resp.text}"
    signup_data = resp.json()
    assert "id" in signup_data, "Signup response missing user id"
    assert signup_data.get("email") == "test55@example.com", "Signup response email mismatch"

    # 2. Login to obtain access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {"username": "test55@example.com", "password": "validpass123"}
    resp = requests.post(login_url, data=login_payload, timeout=20)
    assert resp.status_code == 200, f"Login failed: {resp.status_code} {resp.text}"
    login_data = resp.json()
    token = login_data.get("access_token")
    assert token, "Login response missing access_token"

    # 3. Attempt to create an item with a 256-character description
    item_url = f"{BASE_URL}/api/v1/items/"
    item_payload = {"title": "Valid Title", "description": "a" * 256}
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.post(item_url, json=item_payload, headers=headers, timeout=20)

    # 4. Verify that the service returns a 422 validation error
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}"
    error_data = resp.json()
    assert "detail" in error_data, "Validation error response missing 'detail' field"
    assert isinstance(error_data["detail"], list), "'detail' should be a list of validation errors"
    # Optional: ensure that the error refers to the description field
    description_error = any(
        err.get("loc") and "description" in err.get("loc") for err in error_data["detail"]
    )
    assert description_error, "Validation error does not reference the 'description' field"
