import requests
import pytest

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20

@pytest.mark.timeout(TIMEOUT)
def test_profile_data_retrieval():
    # 1. Create user1
    create_payload = {
        "user": {
            "username": "profilebiouser1",
            "email": "profilebiouser1@test.com",
            "password": "pass123"
        }
    }
    create_resp = requests.post(
        f"{BASE_URL}/users",
        json=create_payload,
        timeout=TIMEOUT
    )
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
    create_json = create_resp.json()
    assert "user" in create_json, "Response missing 'user' key"
    user = create_json["user"]
    assert "token" in user, "User response missing token"
    token = user["token"]

    # 2. Update user1's profile
    update_payload = {
        "user": {
            "bio": "This is my bio text",
            "image": "https://example.com/avatar.jpg"
        }
    }
    update_headers = {
        "Authorization": f"Token {token}"
    }
    update_resp = requests.put(
        f"{BASE_URL}/user",
        json=update_payload,
        headers=update_headers,
        timeout=TIMEOUT
    )
    assert update_resp.status_code == 200, f"Expected 200 OK, got {update_resp.status_code}"
    update_json = update_resp.json()
    # UnwrappedUserResponse returns user object directly
    assert "username" in update_json, "Updated user response missing 'username'"
    assert update_json["bio"] == "This is my bio text", "Bio not updated correctly"
    assert update_json["image"] == "https://example.com/avatar.jpg", "Image not updated correctly"

    # 3. Retrieve profile
    profile_resp = requests.get(
        f"{BASE_URL}/profiles/profilebiouser1",
        timeout=TIMEOUT
    )
    assert profile_resp.status_code == 200, f"Expected 200 OK, got {profile_resp.status_code}"
    profile_json = profile_resp.json()
    assert "profile" in profile_json, "Profile response missing 'profile' key"
    profile = profile_json["profile"]
    assert profile.get("username") == "profilebiouser1", "Username mismatch in profile"
    assert profile.get("bio") == "This is my bio text", "Bio mismatch in profile"
    assert profile.get("image") == "https://example.com/avatar.jpg", "Image mismatch in profile"
    # The following field is optional; we only assert its presence if present
    if "following" in profile:
        assert isinstance(profile["following"], bool), "'following' should be a boolean"

    # 4. Ensure no unexpected fields are present in profile
    # (Only check for required fields; other fields are not asserted)
    required_fields = {"username", "bio", "image", "following"}
    for field in required_fields:
        assert field in profile, f"Profile missing required field '{field}'"
