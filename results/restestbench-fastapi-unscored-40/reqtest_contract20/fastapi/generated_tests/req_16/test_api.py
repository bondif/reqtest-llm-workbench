import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_password_recovery_nonexistent_user():
    """
    Attempt to recover the password for a non-existent user with the email
    'jVgQr@example.com'. The service is expected to return HTTP 404 to indicate
    that the user does not exist.
    """
    email = "jVgQr@example.com"
    url = f"{BASE_URL}/api/v1/password-recovery/{email}"
    # The OpenAPI spec does not document a 404 response for this operation,
    # but the requirement explicitly expects a 404 for a non-existent user.
    # This test will pass only if the service behaves accordingly.
    response = requests.post(url, timeout=20)
    assert response.status_code == 404, (
        f"Expected status code 404 for non-existent user, got {response.status_code}"
    )
