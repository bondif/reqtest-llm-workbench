import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def create_admin_user():
    """Create the admin user if it does not already exist."""
    url = f"{BASE_URL}/api/v1/private/users/"
    payload = {
        "email": "admin@example.com",
        "password": "password123",
        "full_name": "Admin User"
    }
    # The private endpoint does not require auth; it will return 422 if user exists.
    response = requests.post(url, json=payload, timeout=20)
    # If the user already exists, ignore the error.
    if response.status_code not in (200, 422):
        response.raise_for_status()

def get_admin_token():
    """Obtain an access token for the admin user."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
        "scope": ""
    }
    response = requests.post(url, data=data, timeout=20)
    response.raise_for_status()
    return response.json()["access_token"]

def test_duplicate_user_creation_as_admin():
    """
    Verify that an admin cannot create a user with an email that already exists.
    """
    # Ensure the admin user exists
    create_admin_user()

    # Get an access token for the admin
    token = get_admin_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Attempt to create a user with the same email as the admin
    url = f"{BASE_URL}/api/v1/users/"
    payload = {
        "email": "admin@example.com",
        "password": "password123",
        "full_name": "Admin Duplicate"
    }
    response = requests.post(url, json=payload, headers=headers, timeout=20)

    # The API should reject the duplicate with a 422 status code
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"

    # Optionally, verify that the error message indicates a duplicate email
    error_detail = response.json().get("detail", [])
    assert any(
        "email" in str(err.get("loc", [])) and "already exists" in err.get("msg", "").lower()
        for err in error_detail
    ), "Duplicate email error not found in response"
