import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_superuser_cannot_delete_self():
    """
    Test that a superuser cannot delete themselves.
    """
    # 1. Authenticate as the existing superuser to obtain an access token.
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
        # grant_type is optional; omitted to use default
    }
    login_response = requests.post(login_url, data=login_payload, timeout=20)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    login_json = login_response.json()
    assert "access_token" in login_json, "Login response missing access_token"
    access_token = login_json["access_token"]
    assert isinstance(access_token, str) and access_token, "access_token is not a non-empty string"

    # 2. Retrieve the current authenticated user's details and obtain the user's id.
    me_url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {access_token}"}
    me_response = requests.get(me_url, headers=headers, timeout=20)
    assert me_response.status_code == 200, f"Fetching current user failed with status {me_response.status_code}"
    me_json = me_response.json()
    assert "id" in me_json, "User details missing id field"
    user_id = me_json["id"]
    assert isinstance(user_id, str) and user_id, "User id is not a non-empty string"

    # 3. Attempt to delete the user by id using the same superuser access token.
    delete_url = f"{BASE_URL}/api/v1/users/{user_id}"
    delete_response = requests.delete(delete_url, headers=headers, timeout=20)

    # 4. Verify the response status is 403.
    assert delete_response.status_code == 403, f"Expected status 403, got {delete_response.status_code}"

    # 5. Verify the response JSON 'detail' field equals the expected message.
    delete_json = delete_response.json()
    expected_detail = "Super users are not allowed to delete themselves"
    assert "detail" in delete_json, "Response JSON missing 'detail' field"
    assert delete_json["detail"] == expected_detail, (
        f"Expected detail '{expected_detail}', got '{delete_json['detail']}'"
    )

    # Note: The test assumes that the superuser's token is valid and that the user exists.
    # If the token expires or the user has been deleted prior to this test, the test will fail.
    # This behavior is intentional to ensure the requirement is enforced.
