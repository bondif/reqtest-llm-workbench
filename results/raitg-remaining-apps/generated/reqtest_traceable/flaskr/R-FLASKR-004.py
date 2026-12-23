import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.timeout(20)
def test_register_missing_username():
    """
    Test that POST /auth/register without a username returns an error message.
    The test expects a 4xx response (commonly 400 or 422) and that the response
    body contains indications that the username field is required.
    """
    # Unique test data: only provide a password, omit username
    payload = {"password": "TestPass123!"}

    # Send the request with a finite timeout
    response = requests.post(
        f"{BASE_URL}/auth/register",
        json=payload,
        timeout=20
    )

    # The service should not succeed; it should return a client error
    assert response.status_code in (400, 422), (
        f"Expected 400 or 422 status code for missing username, got {response.status_code}"
    )

    # The response body should mention that the username is required.
    # We cannot assert the exact wording because the specification does not
    # define it, but we can check for common indicators.
    text = response.text.lower()
    assert "username" in text, (
        "Response does not mention 'username'; expected an error about missing username."
    )
    assert "required" in text, (
        "Response does not mention that the field is required; expected an error about missing username."
    )
