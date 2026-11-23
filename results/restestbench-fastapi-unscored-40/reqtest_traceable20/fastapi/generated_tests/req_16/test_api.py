import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.timeout(20)
def test_password_recovery_nonexistent_user():
    """
    Attempt to recover the password for a non-existent user with the email
    'jVgQr@example.com' and verify that the service returns an HTTP 404 status
    code indicating the user does not exist.
    """
    email = "jVgQr@example.com"
    url = f"{BASE_URL}/api/v1/password-recovery/{email}"
    response = requests.post(url, timeout=20)

    # The requirement explicitly expects a 404 status code for a non-existent user.
    assert response.status_code == 404, (
        f"Expected status code 404 for non-existent user, "
        f"but got {response.status_code}"
    )

    # Note: The OpenAPI specification does not document a 404 response for this
    # endpoint. The test focuses solely on the status code as specified in the
    # requirement. No assertions are made about the response body or headers
    # because those are not part of the requirement.
