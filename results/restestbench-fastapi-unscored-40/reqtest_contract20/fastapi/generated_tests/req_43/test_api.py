import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request to avoid hanging


def test_superuser_cannot_delete_self():
    """
    Verify that a superuser cannot delete themselves.

    Steps:
    1. Authenticate as the existing superuser to obtain an access token.
    2. Retrieve the current authenticated user's details to obtain the user id.
    3. Attempt to delete the user by id using the same superuser access token.
    4. Assert that the response status is 403 and the JSON 'detail' field equals
       'Super users are not allowed to delete themselves'.
    """

    # 1. Authenticate as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(
        login_url, data=login_payload, timeout=TIMEOUT
    )
    assert login_response.status_code == 200, (
        f"Login failed with status {login_response.status_code}: "
        f"{login_response.text}"
    )
    login_json = login_response.json()
    access_token = login_json.get("access_token")
    assert access_token, "Login response missing access_token"

    # 2. Retrieve current user details
    me_url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {access_token}"}
    me_response = requests.get(me_url, headers=headers, timeout=TIMEOUT)
    assert me_response.status_code == 200, (
        f"Fetching current user failed with status {me_response.status_code}: "
        f"{me_response.text}"
    )
    me_json = me_response.json()
    user_id = me_json.get("id")
    assert user_id, "Current user response missing id"

    # 3. Attempt to delete the user by id
    delete_url = f"{BASE_URL}/api/v1/users/{user_id}"
    delete_response = requests.delete(
        delete_url, headers=headers, timeout=TIMEOUT
    )

    # 4. Assert 403 Forbidden and correct detail message
    assert delete_response.status_code == 403, (
        f"Expected 403 Forbidden when superuser attempts to delete themselves, "
        f"got {delete_response.status_code}: {delete_response.text}"
    )
    delete_json = delete_response.json()
    expected_detail = "Super users are not allowed to delete themselves"
    actual_detail = delete_json.get("detail")
    assert actual_detail == expected_detail, (
        f"Expected detail message '{expected_detail}', got '{actual_detail}'"
    )
    # Note: The OpenAPI spec does not document a 403 response for this operation,
    # but the requirement explicitly states that superusers should receive a 403
    # with the above detail message. This test ensures that behavior.
