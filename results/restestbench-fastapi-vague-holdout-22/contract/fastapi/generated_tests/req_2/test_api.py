import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_create_and_retrieve_item():
    """
    Test that an item can be created and subsequently retrieved,
    and that the retrieved item matches the created one.
    """
    # Generate unique user credentials
    unique_email = f"test_{uuid.uuid4().hex}@example.com"
    password = "Password123!"

    # 1. Register a new user (no authentication required)
    signup_payload = {"email": unique_email, "password": password}
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=TIMEOUT,
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    user_id = signup_data.get("id")
    assert user_id, "Signup response missing user id"

    # 2. Obtain an access token via OAuth2 password flow
    # Note: FastAPI's default OAuth2PasswordBearer expects form data with
    # 'username' and 'password' fields. The spec does not specify the exact
    # field names, so we use the common convention.
    login_payload = {"username": unique_email, "password": password}
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_data = login_resp.json()
    access_token = login_data.get("access_token")
    assert access_token, "Login response missing access token"

    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # 3. Create a new item (authenticated)
    item_title = "Test Item"
    item_description = "A test description"
    create_payload = {"title": item_title, "description": item_description}
    create_resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=create_payload,
        headers=auth_headers,
        timeout=TIMEOUT,
    )
    assert create_resp.status_code == 200, f"Item creation failed: {create_resp.text}"
    create_data = create_resp.json()
    # Verify that the response contains the expected fields
    assert create_data.get("title") == item_title, "Created item title mismatch"
    assert create_data.get("description") == item_description, "Created item description mismatch"
    assert create_data.get("owner_id") == user_id, "Created item owner_id mismatch"
    item_id = create_data.get("id")
    assert item_id, "Created item missing id"

    # 4. Retrieve the item by ID (authenticated)
    read_resp = requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=auth_headers,
        timeout=TIMEOUT,
    )
    assert read_resp.status_code == 200, f"Item retrieval failed: {read_resp.text}"
    read_data = read_resp.json()
    # Verify that the retrieved item matches the created one
    assert read_data.get("id") == item_id, "Retrieved item id mismatch"
    assert read_data.get("title") == item_title, "Retrieved item title mismatch"
    assert read_data.get("description") == item_description, "Retrieved item description mismatch"
    assert read_data.get("owner_id") == user_id, "Retrieved item owner_id mismatch"
    # Ensure the response structure matches the creation response
    assert set(read_data.keys()) == set(create_data.keys()), "Response keys differ between create and read"
    # If any of the above assertions fail, the test will fail, indicating a defect.
