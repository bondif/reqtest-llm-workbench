import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_user_item_deletion_and_superuser_access():
    # Generate unique test data
    test_email = f"{uuid.uuid4()}@example.com"
    test_password = "testpass123"
    test_title = f"Test Item {uuid.uuid4()}"

    # 1. Register a new user via signup
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {"email": test_email, "password": test_password}
    signup_resp = requests.post(
        signup_url,
        json=signup_payload,
        headers={"Content-Type": "application/json"},
        timeout=TIMEOUT,
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.status_code} {signup_resp.text}"
    signup_data = signup_resp.json()
    assert "email" in signup_data and signup_data["email"] == test_email
    assert "id" in signup_data, "Signup response missing user id"

    user_id = signup_data["id"]

    # 2. Authenticate to get a token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {"username": test_email, "password": test_password}
    login_resp = requests.post(
        login_url,
        data=login_payload,
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.status_code} {login_resp.text}"
    login_data = login_resp.json()
    assert "access_token" in login_data, "Login response missing access_token"
    user_token = login_data["access_token"]

    # 3. Create an item using that token
    create_item_url = f"{BASE_URL}/api/v1/items/"
    create_item_payload = {"title": test_title}
    create_item_resp = requests.post(
        create_item_url,
        json=create_item_payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {user_token}",
        },
        timeout=TIMEOUT,
    )
    assert create_item_resp.status_code == 200, f"Create item failed: {create_item_resp.status_code} {create_item_resp.text}"
    create_item_data = create_item_resp.json()
    assert "id" in create_item_data, "Create item response missing id"
    assert "title" in create_item_data and create_item_data["title"] == test_title
    assert "owner_id" in create_item_data and create_item_data["owner_id"] == user_id

    item_id = create_item_data["id"]

    # 4. Delete the user's own account
    delete_user_url = f"{BASE_URL}/api/v1/users/me"
    delete_user_resp = requests.delete(
        delete_user_url,
        headers={"Authorization": f"Bearer {user_token}"},
        timeout=TIMEOUT,
    )
    assert delete_user_resp.status_code == 200, f"Delete user failed: {delete_user_resp.status_code} {delete_user_resp.text}"
    delete_user_data = delete_user_resp.json()
    # The specification does not define the exact message, but the requirement specifies it
    assert delete_user_data.get("message") == "User deleted successfully", (
        f"Unexpected delete user message: {delete_user_data.get('message')}"
    )

    # 5. Login as superuser
    superuser_email = "admin@example.com"
    superuser_password = "password123"
    superuser_login_resp = requests.post(
        login_url,
        data={"username": superuser_email, "password": superuser_password},
        timeout=TIMEOUT,
    )
    assert superuser_login_resp.status_code == 200, f"Superuser login failed: {superuser_login_resp.status_code} {superuser_login_resp.text}"
    superuser_login_data = superuser_login_resp.json()
    assert "access_token" in superuser_login_data, "Superuser login response missing access_token"
    superuser_token = superuser_login_data["access_token"]

    # 6. Attempt to GET the item by ID as superuser
    get_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    get_item_resp = requests.get(
        get_item_url,
        headers={"Authorization": f"Bearer {superuser_token}"},
        timeout=TIMEOUT,
    )
    # The specification does not document a 404 response for this operation, but the requirement expects it
    assert get_item_resp.status_code == 404, f"Expected 404 when accessing deleted item, got {get_item_resp.status_code}"
    get_item_data = get_item_resp.json()
    # The specification does not define the detail field, but the requirement specifies it
    assert get_item_data.get("detail") == "Item not found", (
        f"Unexpected detail for deleted item: {get_item_data.get('detail')}"
    )
    # End of test
    # All assertions above ensure the required behavior is met.
