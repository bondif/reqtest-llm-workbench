import pytest
import requests

BASE_URL = "http://127.0.0.1:3000"

def create_user(username: str, email: str, password: str):
    url = f"{BASE_URL}/users"
    payload = {"user": {"username": username, "email": email, "password": password}}
    resp = requests.post(url, json=payload, timeout=20)
    assert resp.status_code == 201, f"User creation failed: {resp.status_code} {resp.text}"
    data = resp.json()
    assert "user" in data, "Response missing 'user' key"
    assert "token" in data["user"], "Response missing 'token' key"
    return data["user"]["token"]

def test_follow_user_flow():
    # Create two users
    token1 = create_user("follower1", "follower1@test.com", "pass123")
    token2 = create_user("followee1", "followee1@test.com", "pass123")

    # Follow user2 using user1's token
    follow_url = f"{BASE_URL}/profiles/followee1/follow"
    headers = {"Authorization": token1}
    follow_resp = requests.post(follow_url, headers=headers, timeout=20)
    assert follow_resp.status_code == 201, f"Follow failed: {follow_resp.status_code} {follow_resp.text}"
    follow_data = follow_resp.json()
    assert "profile" in follow_data, "Follow response missing 'profile'"
    profile = follow_data["profile"]
    assert profile.get("following") is True, "Profile 'following' should be True after following"
    assert profile.get("username") == "followee1", "Profile username mismatch after following"

    # Verify following status via GET profile
    get_profile_url = f"{BASE_URL}/profiles/followee1"
    get_resp = requests.get(get_profile_url, headers=headers, timeout=20)
    assert get_resp.status_code == 200, f"Get profile failed: {get_resp.status_code} {get_resp.text}"
    get_data = get_resp.json()
    assert "profile" in get_data, "Get profile response missing 'profile'"
    get_profile = get_data["profile"]
    assert get_profile.get("following") is True, "Profile 'following' should be True after following"

    # Attempt to follow self
    self_follow_url = f"{BASE_URL}/profiles/follower1/follow"
    self_resp = requests.post(self_follow_url, headers=headers, timeout=20)
    assert self_resp.status_code == 400, f"Self-follow should return 400, got {self_resp.status_code}"
    # The error message may be nested; check that the string contains the expected phrase
    error_text = str(self_resp.json())
    assert "cannot be equal" in error_text, f"Error message does not contain expected text: {error_text}"
