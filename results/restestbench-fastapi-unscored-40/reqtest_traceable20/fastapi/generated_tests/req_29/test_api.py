import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_update_user_profile():
    # Generate unique test data
    email = f"{uuid.uuid4()}@example.com"
    password = "Password123!"
    initial_full_name = "Test User"

    # 1. Register a new normal user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {"email": email, "password": password, "full_name": initial_full_name}
    r = requests.post(signup_url, json=signup_payload, timeout=20)
    assert r.status_code == 200, f"Signup failed: {r.status_code} {r.text}"
    signup_resp = r.json()
    assert "id" in signup_resp, "Signup response missing user id"

    # 2. Obtain an access token
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    token_payload = {
        "grant_type": "password",
        "username": email,
        "password": password,
        "scope": "",
    }
    r = requests.post(token_url, data=token_payload, timeout=20)
    assert r.status_code == 200, f"Token request failed: {r.status_code} {r.text}"
    token_resp = r.json()
    assert "access_token" in token_resp, "Token response missing access_token"
    access_token = token_resp["access_token"]

    # 3. Update the authenticated user's profile
    update_url = f"{BASE_URL}/api/v1/users/me"
    new_email = f"{uuid.uuid4()}@example.com"
    update_payload = {"email": new_email, "full_name": "Updated Name"}
    headers = {"Authorization": f"Bearer {access_token}"}
    r = requests.patch(update_url, json=update_payload, headers=headers, timeout=20)
    assert r.status_code == 200, f"Update failed: {r.status_code} {r.text}"
    update_resp = r.json()

    # 4. Verify the update operation returns status 200
    # (already asserted above)

    # 5. Verify the response body has 'email' equal to the random email
    assert "email" in update_resp, "Update response missing 'email' field"
    assert update_resp["email"] == new_email, (
        f"Email not updated correctly: expected {new_email}, got {update_resp['email']}"
    )

    # 6. Verify the response body has 'full_name' equal to "Updated Name"
    assert "full_name" in update_resp, "Update response missing 'full_name' field"
    assert update_resp["full_name"] == "Updated Name", (
        f"Full name not updated correctly: expected 'Updated Name', got {update_resp['full_name']}"
    )

    # Note: The test assumes the API returns the updated user object with 'email' and 'full_name' fields,
    # which is documented in the OpenAPI schema for the update operation. If the API omits these fields,
    # the test will fail, indicating a defect.
