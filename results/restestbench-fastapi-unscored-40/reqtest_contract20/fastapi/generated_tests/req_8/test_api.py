import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_second_user_cannot_update_first_user_item():
    # Generate unique data for the first user
    first_email = f"first{uuid.uuid4().hex}@example.com"
    first_password = "password123"

    # Register the first user
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": first_email, "password": first_password},
        timeout=TIMEOUT,
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    first_user_id = signup_resp.json()["id"]

    # Log in the first user to obtain an access token
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": first_email, "password": first_password},
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    first_token = login_resp.json()["access_token"]

    # Create an item owned by the first user
    # NOTE: The OpenAPI snippet does not list a POST /api/v1/items endpoint,
    # but the requirement assumes such an endpoint exists. We use it here
    # with the minimal fields that are likely required: title and description.
    item_title = f"Item {uuid.uuid4().hex}"
    create_item_resp = requests.post(
        f"{BASE_URL}/api/v1/items",
        json={"title": item_title, "description": "A test item"},
        headers={"Authorization": f"Bearer {first_token}"},
        timeout=TIMEOUT,
    )
    assert create_item_resp.status_code == 200, f"Item creation failed: {create_item_resp.text}"
    item_id = create_item_resp.json()["id"]

    # Generate unique data for the second user
    second_email = f"second{uuid.uuid4().hex}@example.com"
    second_password = "password123"

    # Register the second user
    signup_resp2 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": second_email, "password": second_password},
        timeout=TIMEOUT,
    )
    assert signup_resp2.status_code == 200, f"Second signup failed: {signup_resp2.text}"
    second_user_id = signup_resp2.json()["id"]

    # Log in the second user to obtain an access token
    login_resp2 = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": second_email, "password": second_password},
        timeout=TIMEOUT,
    )
    assert login_resp2.status_code == 200, f"Second login failed: {login_resp2.text}"
    second_token = login_resp2.json()["access_token"]

    # Attempt to update the first user's item using the second user's token
    update_resp = requests.put(
        f"{BASE_URL}/api/v1/items/{item_id}",
        json={"title": "Updated Title"},
        headers={"Authorization": f"Bearer {second_token}"},
        timeout=TIMEOUT,
    )
    # The requirement specifies that this operation should fail with HTTP 400
    # and a detail message 'Not enough permissions'.
    assert update_resp.status_code == 400, f"Unexpected status code: {update_resp.status_code}"
    assert (
        update_resp.json().get("detail") == "Not enough permissions"
    ), f"Unexpected detail message: {update_resp.json().get('detail')}"
