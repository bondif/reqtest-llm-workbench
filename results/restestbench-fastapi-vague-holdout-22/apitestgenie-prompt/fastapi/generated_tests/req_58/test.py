import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def create_user(email: str, password: str, full_name: str = "Test User"):
    """Create a new user via the signup endpoint."""
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {"email": email, "password": password, "full_name": full_name}
    response = requests.post(url, json=payload, timeout=20)
    response.raise_for_status()
    return response.json()  # returns UserPublic

def get_token(email: str, password: str):
    """Obtain an OAuth2 access token for the given user."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "username": email,
        "password": password,
        # grant_type is optional; default is password
    }
    response = requests.post(url, data=data, timeout=20)
    response.raise_for_status()
    return response.json()["access_token"]

def test_user_profile_update_rejects_invalid_email():
    # Arrange: create a unique user
    unique_id = uuid.uuid4().hex[:8]
    email = f"user_{unique_id}@example.com"
    password = "StrongPass123"
    create_user(email, password)

    # Obtain token
    token = get_token(email, password)
    headers = {"Authorization": f"Bearer {token}"}

    # Act: attempt to update email to an invalid format
    update_url = f"{BASE_URL}/api/v1/users/me"
    payload = {"email": "invalid@"}  # invalid email format
    response = requests.patch(update_url, json=payload, headers=headers, timeout=20)

    # Assert: should receive a 422 Validation Error
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"
    # Optional: verify that the response contains validation details
    error_content = response.json()
    assert "detail" in error_content, "Response missing 'detail' field"
    assert isinstance(error_content["detail"], list), "'detail' should be a list"
    # Check that at least one error refers to the email field
    email_error = next(
        (err for err in error_content["detail"] if "email" in err.get("loc", [])),
        None,
    )
    assert email_error is not None, "No validation error reported for 'email' field"
