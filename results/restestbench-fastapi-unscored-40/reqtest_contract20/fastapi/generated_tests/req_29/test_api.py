import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_update_user_profile():
    """
    Test that a newly registered user can obtain an access token and update their profile.
    The test verifies that the update operation returns status 200 and that the response
    body contains the updated email and full name.
    """
    # Generate unique test data
    original_email = f"{uuid.uuid4()}@example.com"
    password = "Password123!"
    # Register a new user
    signup_payload = {"email": original_email, "password": password}
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=TIMEOUT,
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    # The signup response should contain the user's email and id
    assert signup_data.get("email") == original_email
    assert "id" in signup_data

    # Obtain an access token using the registered credentials
    token_payload = {"username": original_email, "password": password}
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=token_payload,
        timeout=TIMEOUT,
    )
    assert token_resp.status_code == 200, f"Token request failed: {token_resp.text}"
    token_data = token_resp.json()
    access_token = token_data.get("access_token")
    assert access_token, "No access token returned"

    # Prepare new profile data
    new_email = f"{uuid.uuid4()}@example.com"
    new_full_name = "Updated Name"

    # Update the authenticated user's profile
    update_payload = {"email": new_email, "full_name": new_full_name}
    update_headers = {"Authorization": f"Bearer {access_token}"}
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        json=update_payload,
        headers=update_headers,
        timeout=TIMEOUT,
    )
    assert update_resp.status_code == 200, f"Update failed: {update_resp.text}"
    update_data = update_resp.json()
    # Verify that the response contains the updated email and full name
    assert update_data.get("email") == new_email, "Email not updated correctly"
    assert update_data.get("full_name") == new_full_name, "Full name not updated correctly"
    # The response should also contain the user's id
    assert "id" in update_data, "User ID missing in update response"
    # Optional: verify that the id matches the original user id
    assert update_data["id"] == signup_data["id"], "User ID mismatch after update"
