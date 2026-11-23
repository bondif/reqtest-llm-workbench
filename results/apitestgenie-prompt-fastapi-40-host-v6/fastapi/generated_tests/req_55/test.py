import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_item_description_length_validation():
    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    user_payload = {
        "email": "test55@example.com",
        "password": "validpass123",
        "full_name": "Test User"
    }
    resp = requests.post(signup_url, json=user_payload, timeout=20)
    # If the user already exists, the API will return 422; ignore that case
    if resp.status_code not in (200, 422):
        resp.raise_for_status()

    # 2. Log in to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "test55@example.com",
        "password": "validpass123"
    }
    resp = requests.post(login_url, data=login_payload, timeout=20)
    resp.raise_for_status()
    token = resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Attempt to create an item with a 256‑character description
    items_url = f"{BASE_URL}/api/v1/items/"
    long_description = "a" * 256  # 256 characters, exceeding the 255 limit
    item_payload = {
        "title": "Valid Title",
        "description": long_description
    }
    resp = requests.post(items_url, json=item_payload, headers=headers, timeout=20)

    # 4. Verify that the API returns a 422 validation error
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}"
