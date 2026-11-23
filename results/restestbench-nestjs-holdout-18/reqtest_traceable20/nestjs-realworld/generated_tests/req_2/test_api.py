import json
import pytest
import requests

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20  # seconds


def register_user(username: str, email: str, password: str) -> str:
    """
    Register a new user. If the user already exists, log in instead.
    Returns the JWT token.
    """
    payload = {"user": {"username": username, "email": email, "password": password}}
    resp = requests.post(
        f"{BASE_URL}/users",
        json=payload,
        headers={"Content-Type": "application/json"},
        timeout=TIMEOUT,
    )
    if resp.status_code == 201:
        data = resp.json()
        return data["user"]["token"]
    elif resp.status_code == 422:
        # User likely already exists; attempt to log in
        login_payload = {"user": {"email": email, "password": password}}
        login_resp = requests.post(
            f"{BASE_URL}/users/login",
            json=login_payload,
            headers={"Content-Type": "application/json"},
            timeout=TIMEOUT,
        )
        if login_resp.status_code in (200, 201):
            return login_resp.json()["user"]["token"]
        else:
            raise RuntimeError(f"Login failed for existing user {username}: {login_resp.status_code}")
    else:
        raise RuntimeError(f"Unexpected status {resp.status_code} during registration of {username}")


@pytest.fixture(scope="module")
def user1_token():
    return register_user("follower1", "follower1@test.com", "pass123")


@pytest.fixture(scope="module")
def user2_token():
    return register_user("followee1", "followee1@test.com", "pass123")


def auth_header(token: str) -> dict:
    return {"Authorization": f"Token {token}"}


def test_following_behavior(user1_token, user2_token):
    # 1. Follow user2 by user1
    follow_resp = requests.post(
        f"{BASE_URL}/profiles/followee1/follow",
        headers=auth_header(user1_token),
        timeout=TIMEOUT,
    )
    # Requirement: Verify the response status is 201
    assert follow_resp.status_code == 201, f"Expected 201, got {follow_resp.status_code}"
    follow_data = follow_resp.json()
    # Requirement: Verify the response body profile has 'following' equal to true
    assert "profile" in follow_data, "Response missing 'profile' key"
    profile = follow_data["profile"]
    assert profile.get("following") is True, f"Expected following=True, got {profile.get('following')}"
    # Requirement: Verify 'username' equal to 'followee1'
    assert profile.get("username") == "followee1", f"Expected username='followee1', got {profile.get('username')}"

    # 2. GET the profile of user2 with user1's token
    get_resp = requests.get(
        f"{BASE_URL}/profiles/followee1",
        headers=auth_header(user1_token),
        timeout=TIMEOUT,
    )
    assert get_resp.status_code == 200, f"Expected 200, got {get_resp.status_code}"
    get_data = get_resp.json()
    assert "profile" in get_data, "GET response missing 'profile' key"
    get_profile = get_data["profile"]
    # Requirement: Verify 'following' is true
    assert get_profile.get("following") is True, f"Expected following=True, got {get_profile.get('following')}"

    # 3. Attempt to follow themselves
    self_follow_resp = requests.post(
        f"{BASE_URL}/profiles/follower1/follow",
        headers=auth_header(user1_token),
        timeout=TIMEOUT,
    )
    # Requirement: Verify this returns status 400
    assert self_follow_resp.status_code == 400, f"Expected 400, got {self_follow_resp.status_code}"
    self_follow_data = self_follow_resp.json()
    # Requirement: Verify message containing 'cannot be equal'
    assert "errors" in self_follow_data, "Error response missing 'errors' key"
    errors = self_follow_data["errors"]
    assert "body" in errors, "Error response missing 'body' key"
    body_errors = errors["body"]
    # The error message may be in any element of the array
    assert any(
        isinstance(msg, str) and "cannot be equal" in msg.lower() for msg in body_errors
    ), f"Expected error message containing 'cannot be equal', got {body_errors}"
    # Note: The exact wording of the error message is not specified beyond containing the phrase.
    # If the service uses a different phrasing, this test will fail, indicating a defect.
