import uuid
import time

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def register_user(email: str, password: str, full_name: str) -> dict:
    """Register a new user via the public signup endpoint."""
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {"email": email, "password": password, "full_name": full_name}
    resp = requests.post(url, json=payload, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()


def login_user(email: str, password: str) -> str:
    """Obtain an OAuth2 access token for the given user."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    resp = requests.post(url, data=data, timeout=TIMEOUT)
    resp.raise_for_status()
    token = resp.json()["access_token"]
    return token


def create_item(token: str, title: str, description: str = "") -> requests.Response:
    """Create an item using the authenticated endpoint."""
    url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title, "description": description}
    return requests.post(url, json=payload, headers=headers, timeout=TIMEOUT)


@pytest.fixture(scope="module")
def auth_token():
    """Fixture that registers a user and returns a valid access token."""
    unique_id = uuid.uuid4().hex[:8]
    email = f"test{unique_id}@example.com"
    password = "Password123"
    full_name = "Test User"

    register_user(email, password, full_name)
    # Small delay to allow the user to be persisted before login
    time.sleep(0.1)
    return login_user(email, password)


def test_item_title_length_limit(auth_token):
    """
    Item creation should reject title longer than 255 characters.
    This test attempts to create an item with a 256-character title
    and expects a 422 Validation Error response.
    """
    long_title = "a" * 256  # 256 characters, 1 more than allowed
    response = create_item(auth_token, long_title, description="Test description")

    # The OpenAPI spec documents a 422 response for validation errors.
    assert response.status_code == 422, (
        f"Expected status 422 for title > 255 chars, got {response.status_code}"
    )

    # Optional: verify that the response contains a validation error detail.
    # The exact structure may vary; we check for the presence of 'detail'.
    json_resp = response.json()
    assert "detail" in json_resp, "Response JSON should contain 'detail' key for validation errors"
    # The 'detail' field is expected to be a list of error objects.
    assert isinstance(json_resp["detail"], list), "'detail' should be a list of validation errors"
    # Each error object should contain 'loc', 'msg', and 'type'.
    for err in json_resp["detail"]:
        assert all(k in err for k in ("loc", "msg", "type")), (
            f"Validation error object missing expected keys: {err}"
        )
    # No further assertions are made to avoid testing undocumented behavior.
