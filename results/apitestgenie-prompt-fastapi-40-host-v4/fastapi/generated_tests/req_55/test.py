import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_item_description_length_validation():
    """
    Test that creating an item with a description longer than 255 characters
    results in a 422 validation error.
    """
    # 1. Register the user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test55@example.com",
        "password": "validpass123"
    }
    signup_resp = requests.post(signup_url, json=signup_payload, timeout=20)

    # If the user already exists, ignore the 422 error and proceed
    if signup_resp.status_code not in (200, 422):
        pytest.fail(f"Signup failed with status {signup_resp.status_code}: {signup_resp.text}")

    # 2. Log in to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "test55@example.com",
        "password": "validpass123"
    }
    login_resp = requests.post(login_url, data=login_payload, timeout=20)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token = login_resp.json()["access_token"]

    # 3. Attempt to create an item with a 256‑character description
    item_url = f"{BASE_URL}/api/v1/items/"
    item_payload = {
        "title": "Valid Title",
        "description": "a" * 256  # 256 characters
    }
    headers = {"Authorization": f"Bearer {token}"}
    item_resp = requests.post(item_url, json=item_payload, headers=headers, timeout=20)

    # 4. Verify that the response status is 422
    assert item_resp.status_code == 422, (
        f"Expected status 422 for too long description, got {item_resp.status_code}: "
        f"{item_resp.text}"
    )
