import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_item_creation_rejects_null_title():
    # Create a unique user
    email = f"{uuid.uuid4()}@example.com"
    password = "Password123!"
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {"email": email, "password": password}
    resp = requests.post(signup_url, json=signup_payload, timeout=20)
    assert resp.status_code == 200, f"Signup failed: {resp.status_code} {resp.text}"

    # Obtain an access token
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    token_data = {"username": email, "password": password, "grant_type": "password"}
    resp = requests.post(token_url, data=token_data, timeout=20)
    assert resp.status_code == 200, f"Token request failed: {resp.status_code} {resp.text}"
    token = resp.json().get("access_token")
    assert token, "No access token received"

    # Attempt to create an item with a null title
    create_url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": None}
    resp = requests.post(create_url, json=payload, headers=headers, timeout=20)
    assert resp.status_code == 422, f"Expected 422 for null title, got {resp.status_code}"
