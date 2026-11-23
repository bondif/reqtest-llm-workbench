import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def create_user(email: str, password: str, full_name: str) -> dict:
    """Create a new user via the public endpoint."""
    url = f"{BASE_URL}/api/v1/private/users/"
    payload = {"email": email, "password": password, "full_name": full_name}
    resp = requests.post(url, json=payload, timeout=TIMEOUT)
    resp.raise_for_status()  # will raise if status is not 2xx
    return resp.json()


def login_user(username: str, password: str) -> str:
    """Obtain an access token for a user."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {"username": username, "password": password}
    resp = requests.post(url, data=data, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()["access_token"]


def delete_user(user_id: str, token: str) -> requests.Response:
    """Attempt to delete a user with the given token."""
    url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(url, headers=headers, timeout=TIMEOUT)


@pytest.mark.timeout(TIMEOUT)
def test_user_cannot_delete_another_user():
    # Create two distinct users with unique emails
    user1_email = f"{uuid.uuid4()}@example.com"
    user2_email = f"{uuid.uuid4()}@example.com"
    password = "Password123!"

    user1 = create_user(user1_email, password, "User One")
    user2 = create_user(user2_email, password, "User Two")

    # Login as the first user to obtain a token
    token_user1 = login_user(user1_email, password)

    # Attempt to delete the second user while authenticated as the first user
    delete_resp = delete_user(user2["id"], token_user1)

    # The requirement states that a user must not be able to delete another user.
    # Therefore, the response should not indicate a successful deletion (status 200).
    # The exact error status code is not specified in the OpenAPI spec, so we only
    # assert that it is not 200. If the service incorrectly allows deletion,
    # this assertion will fail.
    assert delete_resp.status_code != 200, (
        f"Unexpected success: deleting another user returned status {delete_resp.status_code}"
    )
    # Optionally, we could check that the response contains an error message,
    # but the spec does not define the error schema for this case, so we omit it.
