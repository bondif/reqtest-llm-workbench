import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_superuser_token():
    """Obtain an OAuth2 access token for the superuser."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    response = requests.post(url, data=data, timeout=20)
    response.raise_for_status()
    return response.json()["access_token"]

@pytest.mark.integration
def test_update_password_same_as_current():
    """
    Verify that attempting to set the new password equal to the current password
    results in a 400 Bad Request with the expected error detail.
    """
    token = get_superuser_token()
    headers = {"Authorization": f"Bearer {token}"}

    url = f"{BASE_URL}/api/v1/users/me/password"
    payload = {
        "current_password": "password123",
        "new_password": "password123",
    }

    response = requests.patch(url, json=payload, headers=headers, timeout=20)

    # Expect HTTP 400 Bad Request
    assert response.status_code == 400, f"Expected 400, got {response.status_code}"

    # Parse JSON response and verify the detail message
    json_resp = response.json()
    assert "detail" in json_resp, "Response JSON missing 'detail' field"
    expected_detail = "New password cannot be the same as the current one"
    assert json_resp["detail"] == expected_detail, (
        f"Expected detail '{expected_detail}', got '{json_resp['detail']}'"
    )
