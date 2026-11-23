import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def signup_user(email: str, password: str, full_name: str = None) -> dict:
    """Create a new user via the signup endpoint."""
    payload = {"email": email, "password": password}
    if full_name:
        payload["full_name"] = full_name
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload,
        timeout=20,
    )
    assert resp.status_code == 200, f"Signup failed: {resp.status_code} {resp.text}"
    return resp.json()

def login_user(email: str, password: str) -> str:
    """Obtain an access token for a user."""
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=data,
        timeout=20,
    )
    assert resp.status_code == 200, f"Login failed: {resp.status_code} {resp.text}"
    token = resp.json().get("access_token")
    assert token, "No access token returned"
    return token

def get_user_by_id(user_id: str, token: str) -> requests.Response:
    """Attempt to retrieve a user by ID using the provided token."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=headers,
        timeout=20,
    )

@pytest.mark.timeout(120)
def test_registered_user_cannot_retrieve_other_user_by_id():
    """
    Confirm that a registered user cannot retrieve another user by ID.
    The test will pass if the response status code is not 200.
    It will fail if the service incorrectly returns 200.
    """
    # Create two distinct users
    email1 = f"user1-{uuid.uuid4().hex[:8]}@example.com"
    email2 = f"user2-{uuid.uuid4().hex[:8]}@example.com"
    password = "Password123!"

    user1 = signup_user(email1, password)
    user2 = signup_user(email2, password)

    # Login as the first user
    token1 = login_user(email1, password)

    # Attempt to retrieve the second user's data
    resp = get_user_by_id(user2["id"], token1)

    # The requirement states that a user should not be able to retrieve another user's data.
    # Therefore, any status code other than 200 is acceptable.
    assert resp.status_code != 200, (
        f"Unexpectedly retrieved another user's data: status {resp.status_code} "
        f"body {resp.text}"
    )
    # Optional: ensure that the response is not a validation error (422)
    # If the service returns 422, it indicates a different issue (e.g., malformed ID),
    # but it still satisfies the requirement that the data is not accessible.
    # If stricter behavior is desired, uncomment the following line:
    # assert resp.status_code != 422, f"Validation error when retrieving other user: {resp.text}"
    # Note: The OpenAPI spec only documents 200 and 422 for this endpoint; other codes
    # (e.g., 403, 404, 401) are acceptable for a conforming implementation.
