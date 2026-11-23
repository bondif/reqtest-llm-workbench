import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def create_user(email: str, password: str, full_name: str = "Test User"):
    """Create a new user via the signup endpoint. The response is not asserted
    because the requirement does not specify behavior for user creation."""
    payload = {
        "email": email,
        "password": password,
        "full_name": full_name,
    }
    requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload,
        timeout=20,
    )

def login_user(username: str, password: str) -> str:
    """Log in and return the access token. The test will fail if login is
    unsuccessful."""
    data = {
        "grant_type": "password",
        "username": username,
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

def get_item(item_id: str, token: str) -> requests.Response:
    """Attempt to retrieve an item by ID using the provided token."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=headers,
        timeout=20,
    )

def test_login_and_read_nonexistent_item():
    # Create a unique user to ensure login succeeds
    unique_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    password = "Password123"
    create_user(unique_email, password)

    # Log in with the newly created user
    token = login_user(unique_email, password)

    # Generate a random UUID that is unlikely to exist in the database
    nonexistent_id = str(uuid.uuid4())

    # Attempt to read the non-existent item
    resp = get_item(nonexistent_id, token)

    # The requirement explicitly expects a not-found response
    assert resp.status_code == 404, (
        f"Expected 404 Not Found for non-existent item, got {resp.status_code}"
    )
    # Optional: verify that the response body contains a message indicating not found
    # (this is not required by the spec, but can provide additional confidence)
    # If the service returns a different error format, this assertion may be omitted.
    try:
        data = resp.json()
        assert "detail" in data or "message" in data, (
            "Response body does not contain expected error detail"
        )
    except ValueError:
        # Response is not JSON; that's acceptable for a 404 in some implementations
        pass
