import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request

def test_read_nonexistent_item_not_found():
    """
    Test that attempting to read a non-existent item returns a 404 Not Found response.
    The test logs in as a newly created user, obtains an access token, and then
    performs a GET request for a random UUID that is guaranteed not to exist.
    """

    # Create a unique user via the public signup endpoint
    unique_email = f"{uuid.uuid4()}@example.com"
    password = "Password123!"
    signup_payload = {
        "email": unique_email,
        "password": password,
        # full_name is optional; omitted to keep payload minimal
    }
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=TIMEOUT,
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"

    # Log in using the OAuth2 password flow to obtain an access token
    # The token endpoint is defined in the security scheme but not listed in the operations.
    login_payload = {
        "username": unique_email,  # OAuth2 password flow expects 'username'
        "password": password,
        "grant_type": "password",
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token_data = login_resp.json()
    access_token = token_data.get("access_token")
    assert access_token, "No access token received from login"

    # Attempt to read an item with a random UUID that should not exist
    nonexistent_item_id = str(uuid.uuid4())
    headers = {"Authorization": f"Bearer {access_token}"}
    item_resp = requests.get(
        f"{BASE_URL}/api/v1/items/{nonexistent_item_id}",
        headers=headers,
        timeout=TIMEOUT,
    )

    # The requirement explicitly expects a 404 Not Found response for a non-existent item.
    assert item_resp.status_code == 404, f"Expected 404 for non-existent item, got {item_resp.status_code}"
    # Optionally, we could check the response body for a 'detail' field, but the spec does not mandate it.
    # If the service returns a JSON body with a 'detail' key, we could assert its presence:
    # assert "detail" in item_resp.json(), "Missing 'detail' in 404 response"

    # End of test. All assertions above ensure the required behavior.
