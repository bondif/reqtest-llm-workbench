import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def create_user(email: str, password: str, is_superuser: bool = False):
    """Create a user via the public signup endpoint."""
    payload = {
        "email": email,
        "password": password,
        "full_name": "Test User",
        "is_superuser": is_superuser,
    }
    response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload,
        timeout=TIMEOUT,
    )
    response.raise_for_status()
    return response.json()


def login(email: str, password: str):
    """Obtain an OAuth2 access token."""
    data = {
        "username": email,
        "password": password,
        "grant_type": "password",
        "scope": "",
    }
    response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=data,
        timeout=TIMEOUT,
    )
    response.raise_for_status()
    return response.json()["access_token"]


@pytest.fixture
def superuser_token():
    """Create a superuser and return a valid access token."""
    unique_id = uuid.uuid4().hex
    email = f"superuser_{unique_id}@example.com"
    password = "StrongPass123"
    create_user(email, password, is_superuser=True)
    return login(email, password)


def test_superuser_cannot_delete_own_account(superuser_token):
    """
    Verify that a superuser cannot delete their own account.

    The API spec documents a 200 response for a successful deletion.
    A conforming implementation should reject a superuser's attempt to
    delete themselves, resulting in a non-200 status code.
    """
    headers = {"Authorization": f"Bearer {superuser_token}"}
    response = requests.delete(
        f"{BASE_URL}/api/v1/users/me",
        headers=headers,
        timeout=TIMEOUT,
    )
    # The expected behavior is that the status code is not 200.
    assert response.status_code != 200, (
        f"Superuser deletion succeeded with status {response.status_code}. "
        f"Response body: {response.text}"
    )
    # Optional: ensure the response indicates a forbidden action if the API provides it.
    # The exact error code or message is not specified in the spec, so we only check
    # that the status code is not 200. If the API returns 403 or 400, the test will
    # still pass. If it returns 200, the test will fail, indicating a defect.
