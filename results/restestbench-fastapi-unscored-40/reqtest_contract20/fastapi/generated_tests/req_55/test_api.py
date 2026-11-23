import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request


def test_create_item_validation_error():
    """
    Test that creating an item with a 256-character description fails with a 422 status code.
    """
    # Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {"email": "test55@example.com", "password": "validpass123"}
    signup_resp = requests.post(signup_url, json=signup_payload, timeout=TIMEOUT)
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.status_code} {signup_resp.text}"

    # Log in to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {"username": "test55@example.com", "password": "validpass123"}
    login_resp = requests.post(login_url, data=login_payload, timeout=TIMEOUT)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.status_code} {login_resp.text}"
    token = login_resp.json().get("access_token")
    assert token, "No access token received"

    # Attempt to create an item with a 256-character description
    create_item_url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {token}"}
    description = "a" * 256  # 256 characters; spec does not define max length
    create_payload = {"title": "Valid Title", "description": description}
    create_resp = requests.post(create_item_url, json=create_payload, headers=headers, timeout=TIMEOUT)

    # Verify that the service returns a 422 validation error
    assert create_resp.status_code == 422, f"Expected 422, got {create_resp.status_code} {create_resp.text}"
    # Optional: ensure the response contains a detail field describing the validation error
    assert "detail" in create_resp.json(), "Response missing 'detail' key"
