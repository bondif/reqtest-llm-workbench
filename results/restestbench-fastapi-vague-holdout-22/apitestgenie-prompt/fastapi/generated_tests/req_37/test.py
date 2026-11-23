import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
UPDATE_URL_TEMPLATE = f"{BASE_URL}/api/v1/users/{{user_id}}"

@pytest.fixture(scope="module")
def admin_token():
    """
    Authenticate as the admin user and return the bearer token.
    """
    payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    response = requests.post(LOGIN_URL, data=payload, headers=headers, timeout=20)
    assert response.status_code == 200, f"Login failed: {response.text}"
    token = response.json().get("access_token")
    assert token, "No access_token returned"
    return token

def test_admin_update_nonexistent_user_fails(admin_token):
    """
    Attempt to update a user with a random UUID that does not exist.
    The operation should fail (status code != 200).
    """
    random_uuid = str(uuid.uuid4())
    update_url = UPDATE_URL_TEMPLATE.format(user_id=random_uuid)
    headers = {
        "Authorization": f"Bearer {admin_token}",
        "Content-Type": "application/json",
    }
    # Minimal valid update payload
    payload = {"full_name": "Test User"}
    response = requests.patch(update_url, json=payload, headers=headers, timeout=20)

    # The API should not succeed; status code should not be 200.
    assert response.status_code != 200, (
        f"Unexpected success when updating non-existent user: {response.status_code} {response.text}"
    )
    # Optionally, check that the response contains an error detail
    try:
        data = response.json()
        assert "detail" in data or "message" in data, "Error response missing detail/message"
    except ValueError:
        # Response is not JSON; still consider it a failure
        pass
