import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request


def test_create_and_fetch_items():
    # Create a unique user
    email = f"{uuid.uuid4()}@example.com"
    password = "Password123!"
    full_name = "Test User"

    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {"email": email, "password": password, "full_name": full_name}
    signup_resp = requests.post(signup_url, json=signup_payload, timeout=TIMEOUT)
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert "id" in signup_data, "Signup response missing 'id'"
    assert signup_data["email"] == email, "Signup response email mismatch"
    user_id = signup_data["id"]

    # Obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {"username": email, "password": password, "grant_type": "password"}
    login_resp = requests.post(login_url, data=login_payload, timeout=TIMEOUT)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_data = login_resp.json()
    assert "access_token" in login_data, "Login response missing 'access_token'"
    token = login_data["access_token"]
    assert "token_type" in login_data, "Login response missing 'token_type'"
    # The spec defines token_type default as 'bearer'
    assert login_data["token_type"] == "bearer", f"Unexpected token_type: {login_data['token_type']}"

    auth_headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    # Create two items with unique titles
    created_items = []
    for i in range(2):
        title = f"test-item-{uuid.uuid4()}"
        description = f"Test description {i}"
        item_payload = {"title": title, "description": description}
        create_url = f"{BASE_URL}/api/v1/items/"
        create_resp = requests.post(create_url, json=item_payload, headers=auth_headers, timeout=TIMEOUT)
        assert create_resp.status_code == 200, f"Item creation failed: {create_resp.text}"
        item_data = create_resp.json()
        assert "id" in item_data, "Item response missing 'id'"
        assert item_data["title"] == title, "Item title mismatch"
        assert item_data["description"] == description, "Item description mismatch"
        assert "owner_id" in item_data, "Item response missing 'owner_id'"
        assert item_data["owner_id"] == user_id, "Item owner_id mismatch"
        created_items.append(item_data)

    # Fetch all items
    get_url = f"{BASE_URL}/api/v1/items/"
    get_resp = requests.get(get_url, headers=auth_headers, timeout=TIMEOUT)
    assert get_resp.status_code == 200, f"Get items failed: {get_resp.text}"
    get_data = get
