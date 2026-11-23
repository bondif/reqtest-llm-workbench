import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def register_user(email: str, password: str, full_name: str = None) -> requests.Response:
    """Register a new user. Ignores 422 errors caused by duplicate email."""
    payload = {"email": email, "password": password}
    if full_name:
        payload["full_name"] = full_name
    return requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload,
        timeout=20,
    )

def login_user(username: str, password: str) -> str:
    """Log in and return the access token."""
    data = {
        "username": username,
        "password": password,
        "grant_type": "password",
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=data,
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]

def create_item(token: str, title: str, description: str) -> requests.Response:
    """Create an item with the given title and description."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title, "description": description}
    return requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=payload,
        headers=headers,
        timeout=20,
    )

@pytest.mark.parametrize(
    "email,password",
    [("test55@example.com", "validpass123")],
)
def test_item_description_length_validation(email, password):
    """
    Test that creating an item with a 256‑character description fails with 422.
    """
    # 1. Register the user (ignore duplicate errors)
    reg_resp = register_user(email, password)
    if reg_resp.status_code not in (200, 422):
        reg_resp.raise_for_status()

    # 2. Log in to obtain a token
    token = login_user(email, password)

    # 3. Attempt to create an item with a 256‑character description
    long_description = "a" * 256
    create_resp = create_item(token, "Valid Title", long_description)

    # 4. Assert that the response status is 422
    assert create_resp.status_code == 422, (
        f"Expected 422, got {create_resp.status_code}. "
        f"Response: {create_resp.text}"
    )

    # 5. Optionally, verify that the response contains validation details
    try:
        error_detail = create_resp.json()
        assert "detail" in error_detail, "Missing 'detail' in validation error response."
    except ValueError:
        pytest.fail("Response is not valid JSON.")
