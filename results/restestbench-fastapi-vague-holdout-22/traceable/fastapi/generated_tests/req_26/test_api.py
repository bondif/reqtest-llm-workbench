import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def get_admin_token():
    """
    Obtain an OAuth2 access token for the admin user.
    """
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    response = requests.post(login_url, data=payload, timeout=20)
    assert response.status_code == 200, f"Login failed: {response.status_code} {response.text}"
    token_data = response.json()
    assert "access_token" in token_data, "Token not found in login response"
    return token_data["access_token"]

@pytest.mark.parametrize("email_suffix", [uuid.uuid4().hex])
def test_duplicate_user_creation_rejected(email_suffix):
    """
    Test that attempting to create a user with an email that already exists
    results in a rejection (HTTP 422) when performed by an admin.
    """
    token = get_admin_token()
    unique_email = f"testuser+{email_suffix}@example.com"

    user_payload = {
        "email": unique_email,
        "password": "Password123!",
        "full_name": "Test User",
    }

    # First creation should succeed
    create_url = f"{BASE_URL}/api/v1/users/"
    headers = {"Authorization": f"Bearer {token}"}
    first_resp = requests.post(create_url, json=user_payload, headers=headers, timeout=20)
    assert first_resp.status_code == 200, f"First user creation failed: {first_resp.status_code} {first_resp.text}"
    first_user = first_resp.json()
    assert "id" in first_user, "User ID missing in first creation response"

    # Second creation with the same email should be rejected
    second_resp = requests.post(create_url, json=user_payload, headers=headers, timeout=20)
    # According to the OpenAPI spec, a validation error should return 422
    assert second_resp.status_code == 422, (
        f"Duplicate user creation did not return 422 as expected: "
        f"{second_resp.status_code} {second_resp.text}"
    )
    # The response should contain a 'detail' field describing the validation error
    error_content = second_resp.json()
    assert "detail" in error_content, "Validation error response missing 'detail' field"

    # Note: If the implementation returns a different status code (e.g., 409 Conflict),
    # this test will fail, indicating a deviation from the documented behavior.
