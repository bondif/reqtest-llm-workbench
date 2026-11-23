import requests
import pytest

BASE_URL = "http://127.0.0.1:3000/api"

def test_update_user_bio_and_image():
    # Create a new user
    create_payload = {
        "user": {
            "username": "updateuser1",
            "email": "updateuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=create_payload, timeout=20)
    # Accept either 200 or 201 as a successful creation
    assert resp.status_code in (200, 201), f"Create user failed with status {resp.status_code}"
    data = resp.json()
    assert "user" in data, "Create user response missing 'user' key"
    user = data["user"]
    assert "token" in user, "Create user response missing token"
    token = user["token"]
    assert isinstance(token, str) and token, "Token is not a non-empty string"

    # Update the user's bio and image
    update_payload = {
        "user": {
            "bio": "Updated bio text",
            "image": "https://example.com/newimage.jpg"
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp_update = requests.put(f"{BASE_URL}/user", json=update_payload, headers=headers, timeout=20)
    assert resp_update.status_code == 200, f"Update user failed with status {resp_update.status_code}"
    update_data = resp_update.json()
    # UnwrappedUserResponse: no wrapper, directly contains user fields
    assert "bio" in update_data, "Update response missing 'bio'"
    assert "image" in update_data, "Update response missing 'image'"
    assert update_data["bio"] == "Updated bio text", "Updated bio does not match expected value"
    assert update_data["image"] == "https://example.com/newimage.jpg", "Updated image does not match expected value"

    # Retrieve the current user to verify persistence
    resp_get = requests.get(f"{BASE_URL}/user", headers=headers, timeout=20)
    assert resp_get.status_code == 200, f"Get user failed with status {resp_get.status_code}"
    get_data = resp_get.json()
    assert "user" in get_data, "Get user response missing 'user' key"
    get_user = get_data["user"]
    assert get_user.get("bio") == "Updated bio text", "Persisted bio does not match expected value"
    assert get_user.get("image") == "https://example.com/newimage.jpg", "Persisted image does not match expected value"

    # Note: If the user already exists in the system, the create step may return 422.
    # This test assumes a clean environment where 'updateuser1' is not already registered.
