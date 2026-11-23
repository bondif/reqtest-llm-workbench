import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def create_user(email: str, password: str, full_name: str) -> str:
    """Create a new user and return its UUID."""
    payload = {
        "email": email,
        "password": password,
        "full_name": full_name,
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/private/users/",
        json=payload,
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json()["id"]

def get_token(username: str, password: str) -> str:
    """Obtain an OAuth2 access token for the given credentials."""
    data = {
        "username": username,
        "password": password,
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=data,
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]

def read_item(item_id: str, token: str) -> requests.Response:
    """Attempt to read an item with the given ID using the provided token."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=headers,
        timeout=TIMEOUT,
    )

@pytest.mark.timeout(TIMEOUT)
def test_second_user_cannot_read_another_users_item():
    """
    Verify that a second user cannot read another user's item.
    The test creates two users, logs them in, and attempts to read
    an item that belongs to the first user using the second user's token.
    It asserts that the response is not a successful 200 and that
    the status code indicates access denial (401 or 403).
    """
    # Create first user
    user1_email = f"user1_{uuid.uuid4().hex[:8]}@example.com"
    user1_password = "Password123!"
    user1_full_name = "User One"
    user1_id = create_user(user1_email, user1_password, user1_full_name)

    # Create second user
    user2_email = f"user2_{uuid.uuid4().hex[:8]}@example.com"
    user2_password = "Password123!"
    user2_full_name = "User Two"
    user2_id = create_user(user2_email, user2_password, user2_full_name)

    # Obtain tokens
    token_user1 = get_token(user1_email, user1_password)
    token_user2 = get_token(user2_email, user2_password)

    # NOTE: The OpenAPI spec does not provide an endpoint to create items.
    # We assume that an item with the same UUID as the user exists
    # (this is a common pattern in many services but not documented here).
    # If the service does not follow this pattern, the test may fail
    # because the item does not exist. In that case, the test would
    # need to be adapted to use a known existing item ID.
    item_id = user1_id

    # Second user attempts to read the first user's item
    resp = read_item(item_id, token_user2)

    # The request should not succeed with a 200 status code.
    assert resp.status_code != 200, f"Unexpected success: {resp.status_code}"

    # Access should be denied; typical codes are 401 (unauthenticated)
    # or 403 (forbidden). We accept either.
    assert resp.status_code in (401, 403), (
        f"Expected access denied (401 or 403), got {resp.status_code}"
    )

    # The response body should contain a 'detail' field explaining the error.
    # This is a common pattern in FastAPI, but not guaranteed by the spec.
    try:
        detail = resp.json().get("detail")
    except ValueError:
        detail = None
    assert detail is not None, "Response JSON does not contain 'detail' field"
    assert isinstance(detail, str), "'detail' field is not a string"
