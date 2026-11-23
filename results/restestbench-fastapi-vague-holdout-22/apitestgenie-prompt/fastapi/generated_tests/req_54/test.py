import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def create_user(email: str, password: str, full_name: str = "Test User"):
    """Register a new user and return the user data."""
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    payload = {"email": email, "password": password, "full_name": full_name}
    resp = requests.post(signup_url, json=payload, timeout=20)
    resp.raise_for_status()
    return resp.json()

def get_token(email: str, password: str):
    """Obtain an OAuth2 access token for the given credentials."""
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    resp = requests.post(token_url, data=data, timeout=20)
    resp.raise_for_status()
    return resp.json()["access_token"]

@pytest.mark.parametrize("title_length", [256])
def test_item_title_length_validation(title_length):
    # Arrange: create a unique user
    unique_email = f"{uuid.uuid4()}@example.com"
    password = "Password123"
    create_user(unique_email, password)

    # Log in to get a token
    token = get_token(unique_email, password)
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    # Build a title that is exactly title_length characters
    long_title = "a" * title_length
    item_payload = {"title": long_title, "description": "Test description"}

    # Act: attempt to create the item
    create_item_url = f"{BASE_URL}/api/v1/items/"
    resp = requests.post(create_item_url, json=item_payload, headers=headers, timeout=20)

    # Assert: the API should reject the request with a 422 status code
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}"
    # Optional: verify that the error message references the title field
    error_detail = resp.json().get("detail", [])
    assert any(
        err.get("loc") == ["body", "title"] for err in error_detail
    ), "Validation error for 'title' not found in response"
