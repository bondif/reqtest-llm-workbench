import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_user_registration_rejects_7_char_password():
    """
    Verify that the user registration endpoint rejects passwords that are exactly 7 characters long.
    The OpenAPI schema specifies a minimum length of 8 for the password field, so a 7‑character
    password should result in a 422 Validation Error.
    """
    # Unique email to avoid clashes with existing users
    email = f"test-{uuid.uuid4().hex[:8]}@example.com"

    payload = {
        "email": email,
        "password": "abcdefg",  # 7 characters
        "full_name": "Test User"
    }

    url = f"{BASE_URL}/api/v1/users/signup"
    response = requests.post(url, json=payload, timeout=20)

    # The service must return a 422 status code for validation errors
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"

    data = response.json()
    # The response should contain a 'detail' key as defined by HTTPValidationError
    assert "detail" in data, "Response missing 'detail' key"
    assert isinstance(data["detail"], list), "'detail' should be a list"
    # Optional: ensure that the error refers to the password field
    assert any(
        isinstance(err, dict) and "loc" in err and "password" in err["loc"]
        for err in data["detail"]
    ), "Validation error does not reference the password field"
