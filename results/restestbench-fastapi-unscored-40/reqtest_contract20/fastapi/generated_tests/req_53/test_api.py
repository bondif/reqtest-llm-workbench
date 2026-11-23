import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_create_item_with_empty_title_returns_422():
    """
    Test that creating an item with an empty title results in a 422 Validation Error.
    The test follows the requirement steps:
    1. Register a new user via POST /api/v1/users/signup.
    2. Log in to obtain an access token via POST /api/v1/login/access-token.
    3. Attempt to create an item via POST /api/v1/items/ with an empty title.
    4. Verify that the response status code is 422.
    """

    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {"email": "test53@example.com", "password": "validpass123"}
    signup_resp = requests.post(signup_url, json=signup_payload, timeout=TIMEOUT)
    assert signup_resp.status_code == 200, (
        f"Signup failed with status {signup_resp.status_code}: {signup_resp.text}"
    )

    # 2. Log in to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {"username": "test53@example.com", "password": "validpass123"}
    login_resp = requests.post(login_url, data=login_payload, timeout=TIMEOUT)
    assert login_resp.status_code == 200, (
        f"Login failed with status {login_resp.status_code}: {login_resp.text}"
    )
    token = login_resp.json().get("access_token")
    assert token, "Login response did not contain an access token"

    # 3. Attempt to create an item with an empty title
    item_url = f"{BASE_URL}/api/v1/items/"
    item_payload = {"title": "", "description": "Test description"}
    headers = {"Authorization": f"Bearer {token}"}
    item_resp = requests.post(item_url, json=item_payload, headers=headers, timeout=TIMEOUT)

    # 4. Verify that the response status code is 422
    assert item_resp.status_code == 422, (
        f"Expected 422 for empty title, got {item_resp.status_code}: {item_resp.text}"
    )
    # The response body is not asserted beyond the status code to avoid depending on undocumented details.
