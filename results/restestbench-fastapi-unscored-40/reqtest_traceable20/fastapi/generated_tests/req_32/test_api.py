import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def register_user(email: str, password: str = "Password123!", full_name: str = "Test User") -> requests.Response:
    """Register a new user via the public signup endpoint."""
    payload = {"email": email, "password": password, "full_name": full_name}
    return requests.post(f"{BASE_URL}/api/v1/users/signup", json=payload, timeout=20)

def login_user(email: str, password: str = "Password123!") -> requests.Response:
    """Obtain an access token for a user via the OAuth2 password flow."""
    data = {"grant_type": "password", "username": email, "password": password}
    return requests.post(f"{BASE_URL}/api/v1/login/access-token", data=data, timeout=20)

@pytest.mark.parametrize("password", ["Password123!"])
def test_update_email_to_existing_user(password):
    """
    Test that attempting to update a user's email to an email already in use
    results in a 409 Conflict response with the expected detail message.
    """
    # Register the first user
    email1 = f"user1-{uuid.uuid4().hex}@example.com"
    resp1 = register_user(email1, password)
    assert resp1.status_code == 200, f"First user registration failed: {resp1.text}"
    user1 = resp1.json()
    assert "id" in user1, "First user response missing 'id' field"

    # Log in the first user to obtain an access token
    login_resp = login_user(email1, password)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token_data = login_resp.json()
    assert "access_token" in token_data, "Login response missing 'access_token'"
    access_token = token_data["access_token"]

    # Register the second user with a distinct random email
    email2 = f"user2-{uuid.uuid4().hex}@example.com"
    resp2 = register_user(email2, password)
    assert resp2.status_code == 200, f"Second user registration failed: {resp2.text}"
    user2 = resp2.json()
    assert "id" in user2, "Second user response missing 'id' field"

    # Attempt to update the first user's email to the second user's email
    headers = {"Authorization": f"Bearer {access_token}"}
    patch_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        json={"email": email2},
        headers=headers,
        timeout=20,
    )
    # Verify the response status is 409 Conflict
    assert patch_resp.status_code == 409, f"Expected status 409, got {patch_resp.status_code}"
    # Verify the response body contains the expected detail message
    patch_json = patch_resp.json()
    assert "detail" in patch_json, "Response missing 'detail' field"
    assert patch_json["detail"] == "User with this email already exists", (
        f"Unexpected detail message: {patch_json['detail']}"
    )
