import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_register_user_full_name_too_long():
    """
    Attempt to register a new user with a full_name that exceeds the maximum allowed length.
    The service should respond with a 422 Validation Error.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test49@example.com",
        "password": "validpass123",
        "full_name": "a" * 256  # 256 characters, exceeding the 255 limit
    }
    headers = {"Content-Type": "application/json"}

    response = requests.post(url, json=payload, headers=headers, timeout=20)

    # Expected behavior: status code 422
    assert response.status_code == 422, f"Expected status 422, got {response.status_code}"

    # The 422 response should contain a validation error detail (documented by the spec)
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    assert "detail" in data, "Response JSON missing 'detail' key"
