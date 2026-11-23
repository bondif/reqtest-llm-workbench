import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def get_access_token(email: str, password: str) -> str:
    """
    Helper to obtain an OAuth2 access token using the password flow.
    """
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    response = requests.post(token_url, data=data, timeout=20)
    response.raise_for_status()
    return response.json()["access_token"]

@pytest.fixture(scope="module")
def admin_token():
    """
    Fixture that returns a valid access token for the admin user.
    """
    return get_access_token("admin@example.com", "password123")

def test_get_user_by_invalid_uuid(admin_token):
    """
    Test that requesting a user with an invalid UUID format returns a 422 error.
    """
    invalid_user_id = "not-a-uuid"
    url = f"{BASE_URL}/api/v1/users/{invalid_user_id}"
    headers = {"Authorization": f"Bearer {admin_token}"}

    response = requests.get(url, headers=headers, timeout=20)

    # The API should respond with a 422 Unprocessable Entity for invalid UUID
    assert response.status_code == 422, (
        f"Expected status 422, got {response.status_code}. "
        f"Response body: {response.text}"
    )

    # Verify that the response contains a validation error detail
    json_resp = response.json()
    assert "detail" in json_resp, "Response JSON should contain 'detail' key"
    assert isinstance(json_resp["detail"], list), "'detail' should be a list"
    # Check that at least one error refers to the 'user_id' path parameter
    assert any(
        error.get("loc") and error["loc"][0] == "path" and error["loc"][1] == "user_id"
        for error in json_resp["detail"]
    ), "Validation error should reference the 'user_id' path parameter"
