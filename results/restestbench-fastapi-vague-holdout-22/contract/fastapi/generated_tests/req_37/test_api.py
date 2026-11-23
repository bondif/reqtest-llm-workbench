import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
LOGIN_ENDPOINT = f"{BASE_URL}/api/v1/login/access-token"
UPDATE_USER_ENDPOINT_TEMPLATE = f"{BASE_URL}/api/v1/users/{{user_id}}"

TIMEOUT = 20  # seconds


def get_admin_token() -> str:
    """
    Obtain an OAuth2 access token for the admin user.
    """
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    response = requests.post(
        LOGIN_ENDPOINT,
        data=payload,
        timeout=TIMEOUT,
    )
    assert response.status_code == 200, f"Login failed: {response.status_code} {response.text}"
    json_resp = response.json()
    assert "access_token" in json_resp, "Login response missing access_token"
    return json_resp["access_token"]


def test_admin_update_nonexistent_user_fails():
    """
    Test that an admin attempting to update a user with a random UUID fails.
    """
    # Step 1: Authenticate as admin
    token = get_admin_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Step 2: Generate a random UUID that is unlikely to exist
    random_user_id = str(uuid.uuid4())
    assert uuid.UUID(random_user_id).hex, "Generated invalid UUID"

    # Step 3: Attempt to update the non-existent user
    update_url = UPDATE_USER_ENDPOINT_TEMPLATE.format(user_id=random_user_id)
    # The request body must include at least one field defined in the spec.
    # We choose 'email' as it is clearly defined.
    payload = {"email": "new@example.com"}
    response = requests.patch(
        update_url,
        json=payload,
        headers=headers,
        timeout=TIMEOUT,
    )

    # The operation defines a 200 success response and a 422 error response.
    # The requirement states that the update should fail, so we expect a 422.
    assert response.status_code == 422, (
        f"Expected status 422 for non-existent user update, got {response.status_code}"
    )

    # Optional: Verify that the error response contains a 'detail' field as typical for FastAPI validation errors.
    # This is not strictly required by the spec but is a common pattern.
    json_resp = response.json()
    assert "detail" in json_resp, "Error response missing 'detail' field"

    # Ensure that the response body is JSON and not empty
    assert json_resp, "Error response body is empty"

    # The test passes if the update fails with the documented 422 status code.
