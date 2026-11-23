import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def register_user(email: str, password: str, full_name: str = None):
    """Register a new user via the signup endpoint."""
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {"email": email, "password": password}
    if full_name:
        payload["full_name"] = full_name
    response = requests.post(url, json=payload, timeout=20)
    # If the user already exists, the API may return 422; we ignore that for idempotence.
    if response.status_code not in (200, 422):
        response.raise_for_status()
    return response.json()

def login_user(username: str, password: str):
    """Obtain an OAuth2 access token."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {"username": username, "password": password}
    response = requests.post(url, data=data, timeout=20)
    response.raise_for_status()
    return response.json()["access_token"]

def create_item(token: str, title: str, description: str = None):
    """Create an item using the authenticated endpoint."""
    url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    response = requests.post(url, json=payload, headers=headers, timeout=20)
    return response

@pytest.mark.parametrize(
    "email,password,full_name",
    [("test53@example.com", "validpass123", None)],
)
def test_create_item_with_empty_title(email, password, full_name):
    # 1. Register the user
    register_user(email, password, full_name)

    # 2. Log in to get the token
    token = login_user(email, password)

    # 3. Attempt to create an item with an empty title
    response = create_item(token, title="", description="Test description")

    # 4. Verify that the API returns a 422 validation error
    assert response.status_code == 422, (
        f"Expected status 422, got {response.status_code}. "
        f"Response body: {response.text}"
    )
