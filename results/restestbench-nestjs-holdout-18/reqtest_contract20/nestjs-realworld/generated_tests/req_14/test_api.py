import time
import requests
import pytest

BASE_URL = "http://127.0.0.1:3000/api"

def test_update_user_bio_and_image():
    # Generate a unique username to avoid conflicts with existing users
    unique_username = f"updateuser1_{int(time.time() * 1000)}"
    user_payload = {
        "user": {
            "username": unique_username,
            "email": f"{unique_username}@test.com",
            "password": "pass123"
        }
    }

    # Create a new user
    create_resp = requests.post(
        f"{BASE_URL}/users",
        json=user_payload,
        timeout=20
    )
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
    create_data = create_resp.json()
    assert "user" in create_data, "Response missing 'user' key after creation"
    token = create_data["user"].get("token")
    assert token, "Token not found in user creation response"

    # Prepare Authorization header; spec does not specify format, but typical is 'Token <token>'
    auth_header = {"Authorization": f"Token {token}"}

    # Update the user's bio and image
    updated_bio = "Updated bio text"
    updated_image = "https://example.com/newimage.jpg"
    update_payload = {
        "user": {
            "bio": updated_bio,
            "image": updated_image
        }
    }

    update_resp = requests.put(
        f"{BASE_URL}/user",
        json=update_payload,
        headers=auth_header,
        timeout=20
    )
    assert update_resp.status_code == 200, f"Expected 200 OK on update, got {update_resp.status_code}"
    update_data = update_resp.json()
    # PUT /user returns the user object directly (no wrapper)
    assert "bio" in update_data, "Updated response missing 'bio' field"
    assert "image" in update_data, "Updated response missing 'image' field"
    assert update_data["bio"] == updated_bio, f"Expected bio '{updated_bio}', got '{update_data['bio']}'"
    assert update_data["image"] == updated_image, f"Expected image '{updated_image}', got '{update_data['image']}'"

    # Retrieve the current user to verify persistence
    get_resp = requests.get(
        f"{BASE_URL}/user",
        headers=auth_header,
        timeout=20
    )
    assert get_resp.status_code == 200, f"Expected 200 OK on get, got {get_resp.status_code}"
    get_data = get_resp.json()
    assert "user" in get_data, "Get response missing 'user' key"
    user_info = get_data["user"]
    assert "bio" in user_info, "Get response missing 'bio' field"
    assert "image" in user_info, "Get response missing 'image' field"
    assert user_info["bio"] == updated_bio, f"Persisted bio mismatch: expected '{updated_bio}', got '{user_info['bio']}'"
    assert user_info["image"] == updated_image, f"Persisted image mismatch: expected '{updated_image}', got '{user_info['image']}'"
