import json
import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def register_user(email: str, password: str, full_name: str = None):
    """Register a new user and return the created user data."""
    payload = {
        "email": email,
        "password": password,
        "full_name": full_name,
    }
    resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=payload, timeout=20)
    resp.raise_for_status()
    return resp.json()

def get_token(username: str, password: str):
    """Obtain an OAuth2 access token for the given credentials."""
    data = {
        "grant_type": "password",
        "username": username,
        "password": password,
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]

@pytest.fixture(scope="module")
def auth_token():
    """Create a user and return a valid access token."""
    # Use a unique email to avoid conflicts
    unique_id = uuid.uuid4().hex[:8]
    email = f"testuser_{unique_id}@example.com"
    password = "StrongPass123"
    register_user(email, password, full_name="Test User")
    return get_token(email, password)

def test_item_creation_rejects_null_title(auth_token):
    """Item creation should reject null title."""
    headers = {"Authorization": f"Bearer {auth_token}"}
    # Intentionally set title to null
    payload = {
        "title": None,
        "description": "A test item with null title",
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=payload,
        headers=headers,
        timeout=20,
    )
    # Expect a 422 Unprocessable Entity due to validation error
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}"
    # Optional: verify that the response contains a validation error for 'title'
    error_detail = resp.json().get("detail", [])
    title_errors = [e for e in error_detail if "title" in e.get("loc", [])]
    assert title_errors, "Validation error for 'title' not found in response"
