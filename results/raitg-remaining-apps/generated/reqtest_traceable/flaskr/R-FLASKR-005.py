import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.parametrize(
    "payload",
    [
        # Test data: username and email provided, password omitted
        {"username": "testuser123", "email": "test@example.com"},
    ],
)
def test_register_without_password(payload):
    """
    The system shall render the register form with an error message when POST /auth/register omits the password.
    """
    url = f"{BASE_URL}/auth/register"
    # Send form data (application/x-www-form-urlencoded)
    response = requests.post(url, data=payload, timeout=20)

    # The expected behavior is that the server returns a client error status code
    # (e.g., 400 Bad Request or 422 Unprocessable Entity) indicating validation failure.
    # Accept any documented 4xx success code unless the spec requires a specific one.
    assert response.status_code in (400, 422), (
        f"Expected 400 or 422 status code for missing password, got {response.status_code}"
    )

    # The response should contain an error message indicating that the password is required.
    # Since the exact wording is not specified in the requirement or spec, we check for
    # the presence of the words "password" and "required" in the response body.
    text = response.text.lower()
    assert "password" in text, "Response does not mention 'password'"
    assert "required" in text, "Response does not mention 'required'"

    # If the service returns a success status code (e.g., 200 or 201) or does not include
    # the expected error message, this test will fail, indicating a defect in the
    # implementation of the requirement.
