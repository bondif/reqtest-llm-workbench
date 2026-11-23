import pytest
import requests

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20  # seconds per request

# Test data
USERNAME = "profilebiouser1"
EMAIL = "profilebiouser1@test.com"
PASSWORD = "pass123"
BIO = "This is my bio text"
IMAGE_URL = "https://example.com/avatar.jpg"


def test_profile_data_retrieval():
    """
    Test that a user can be created, updated with a bio and image, and that the profile
    endpoint returns the updated data.
    """

    # 1. Create a new user
    create_payload = {
        "user": {
            "username": USERNAME,
            "email": EMAIL,
            "password": PASSWORD,
        }
    }
    create_resp = requests.post(
        f"{BASE_URL}/users",
        json=create_payload,
        timeout=TIMEOUT,
    )
    # Expect a 201 Created response
    assert create_resp.status_code == 201, f"User creation failed: {create_resp.text}"
    create_data = create_resp.json()
    # The spec says the response is wrapped in a 'user' property
    assert "user" in create_data, "Response missing 'user' wrapper on user creation"

    # 2. Log in to obtain a token
    login_payload = {
        "user": {
            "email": EMAIL,
            "password": PASSWORD,
        }
    }
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload,
        timeout=TIMEOUT,
    )
    # Accept either 200 OK or 201 Created
    assert login_resp.status_code in (200, 201), f"Login failed: {login_resp.text}"
    login_data = login_resp.json()
    assert "user" in login_data, "Login response missing 'user' wrapper"
    token = login_data["user"].get("token")
    assert token, "Login response missing token"

    # Helper header for authenticated requests
    auth_headers = {"Authorization": f"Token {token}"}

    # 3. Update the current user's profile with bio and image
    update_payload = {
        "user": {
            "bio": BIO,
            "image": IMAGE_URL,
        }
    }
    update_resp = requests.put(
        f"{BASE_URL}/user",
        json=update_payload,
        headers=auth_headers,
        timeout=TIMEOUT,
    )
    # The spec says the response is a user object directly (no wrapper)
    assert update_resp.status_code == 200, f"Profile update failed: {update_resp.text}"
    update_data = update_resp.json()
    # Verify that the returned user contains the updated fields
    assert update_data.get("bio") == BIO, "Updated bio not reflected in response"
    assert update_data.get("image") == IMAGE_URL, "Updated image not reflected in response"

    # 4. Retrieve the profile by username
    profile_resp = requests.get(
        f"{BASE_URL}/profiles/{USERNAME}",
        timeout=TIMEOUT,
    )
    assert profile_resp.status_code == 200, f"Profile retrieval failed: {profile_resp.text}"
    profile_data = profile_resp.json()

    # The spec requires a top-level 'profile' object
    assert "profile" in profile_data, "Response missing 'profile' key"

    profile = profile_data["profile"]
    # Assert presence of required fields
    assert isinstance(profile, dict), "'profile' should be a JSON object"
    for field in ("username", "bio", "image", "following"):
        assert field in profile, f"Profile missing required field '{field}'"

    # Assert field types
    assert isinstance(profile["username"], str), "'username' should be a string"
    assert isinstance(profile["bio"], str), "'bio' should be a string"
    assert isinstance(profile["image"], str), "'image' should be a string"
    assert isinstance(profile["following"], bool), "'following' should be a boolean"

    # Assert values match what we set
    assert profile["username"] == USERNAME, "Username does not match expected value"
    assert profile["bio"] == BIO, "Bio does not match expected value"
    assert profile["image"] == IMAGE_URL, "Image URL does not match expected value"
    # 'following' is optional for this test; we only check that it is a boolean
    assert isinstance(profile["following"], bool), "Following flag should be boolean"
