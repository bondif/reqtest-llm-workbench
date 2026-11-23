import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
LOGIN_ENDPOINT = f"{BASE_URL}/api/v1/login/access-token"
USER_ENDPOINT_TEMPLATE = f"{BASE_URL}/api/v1/users/{{user_id}}"

ADMIN_CREDENTIALS = {
    "username": "admin@example.com",
    "password": "password123",
    "grant_type": "password",
}

TIMEOUT = 20  # seconds


def get_admin_token() -> str:
    """
    Obtain an OAuth2 access token for the admin user.
    """
    response = requests.post(
        LOGIN_ENDPOINT,
        data=ADMIN_CREDENTIALS,
        timeout=TIMEOUT,
    )
    assert response.status_code == 200, f"Login failed: {response.status_code} {response.text}"
    json_data = response.json()
    assert "access_token" in json_data, "Token not found in login response"
    return json_data["access_token"]


def test_get_user_by_invalid_uuid_rejects():
    """
    Test that requesting a user with an invalid UUID format results in a 422 Validation Error.
    """
    token = get_admin_token()
    headers = {"Authorization": f"Bearer {token}"}

    invalid_user_id = "not-a-uuid"
    url = USER_ENDPOINT_TEMPLATE.format(user_id=invalid_user_id)

    response = requests.get(url, headers=headers, timeout=TIMEOUT)

    # The specification documents a 422 response for validation errors.
    assert response.status_code == 422, (
        f"Expected 422 for invalid UUID, got {response.status_code}: {response.text}"
    )

    # The response should contain a 'detail' field describing the validation error.
    json_data = response.json()
    assert "detail" in json_data, "Response JSON missing 'detail' key for validation error"
    # The 'detail' field is expected to be a list of validation errors.
    assert isinstance(json_data["detail"], list), "'detail' should be a list of errors"
    # Optional: ensure at least one error message is present.
    assert len(json_data["detail"]) > 0, "No validation errors reported in 'detail'"

    # If the service incorrectly accepts the invalid UUID and returns 200,
    # the test will fail due to the status code assertion above.
