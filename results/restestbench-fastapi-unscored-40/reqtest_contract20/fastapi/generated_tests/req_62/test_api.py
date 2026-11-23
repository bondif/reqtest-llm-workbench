import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_signup_with_null_password_returns_422():
    """
    Attempt to register a new user via POST /api/v1/users/signup with email 'test62@example.com',
    password set to null, and full_name 'Test User'. Verify the response status is 422 (validation error).
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test62@example.com",
        "password": None,          # password is declared as a non-nullable string in the spec
        "full_name": "Test User"
    }

    # Send the request with a finite timeout to avoid hanging
    response = requests.post(url, json=payload, timeout=20)

    # The service should reject the null password with a 422 Unprocessable Entity
    assert response.status_code == 422, (
        f"Expected status 422 for null password, got {response.status_code}. "
        f"Response body: {response.text}"
    )
    # Optional: ensure the response is JSON and contains a detail field
    try:
        data = response.json()
    except ValueError:
        pytest.fail(f"Response is not valid JSON: {response.text}")
    assert "detail" in data, "Response JSON should contain a 'detail' key describing the validation error"
    # The detail should mention the password field; this is a typical pattern but not strictly required
    assert any("password" in str(msg).lower() for msg in data.get("detail", [])), (
        "Validation error detail should reference the 'password' field"
    )
