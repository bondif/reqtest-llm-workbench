import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def _generate_unique_email():
    """Generate a unique email address for testing."""
    return f"{uuid.uuid4()}@example.com"

@pytest.mark.parametrize(
    "password,expected_status",
    [
        ("1234567", 422),   # 7 characters – should fail
        ("12345678", 200),  # 8 characters – should succeed
    ],
)
def test_user_registration_password_length(password, expected_status):
    """
    Verify that the registration endpoint rejects passwords shorter than 8 characters
    and accepts passwords that meet the minimum length requirement.
    """
    payload = {
        "email": _generate_unique_email(),
        "password": password,
        "full_name": "Test User",
    }

    response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload,
        timeout=20,
    )

    assert response.status_code == expected_status, (
        f"Expected status {expected_status} for password '{password}', "
        f"got {response.status_code} with body: {response.text}"
    )

    if expected_status == 200:
        # Successful registration should return a UserPublic object
        data = response.json()
        assert "email" in data, "Response missing 'email' field"
        assert data["email"] == payload["email"], "Email mismatch in response"
    else:
        # Validation error should contain a 'detail' field
        error = response.json()
        assert "detail" in error, "Validation error missing 'detail' field"
        # Optional: check that the error message references the password field
        assert any(
            err.get("loc") == ["body", "password"] for err in error.get("detail", [])
        ), "Error does not reference the password field"
