import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

# NOTE: The OpenAPI specification provided is empty, so the exact endpoint paths,
# request payloads, and response codes are not documented. The following test
# assumes common RESTful patterns:
#   - User creation via POST /users with JSON body {"username": ..., "password": ...}
#   - Authentication via POST /login with JSON body {"username": ..., "password": ...}
#   - A 401 Unauthorized status code for incorrect password attempts.
# If the actual service uses different paths or status codes, this test will fail,
# which is acceptable because it indicates a deviation from the expected behavior.

@pytest.mark.timeout(30)
def test_incorrect_password_error():
    """
    Test that the system returns an 'Incorrect password.' error when the password
    hash comparison fails during authentication.
    """
    # Unique test data
    username = "testuser_incorrect_password"
    correct_password = "CorrectPass123!"
    wrong_password = "WrongPass456!"

    # Step 1: Create a user with a known correct password
    create_resp = requests.post(
        f"{BASE_URL}/users",
        json={"username": username, "password": correct_password},
        timeout=20,
    )
    # Accept either 200 OK or 201 Created for successful user creation
    assert create_resp.status_code in (200, 201), (
        f"User creation failed: {create_resp.status_code} {create_resp.text}"
    )

    # Step 2: Attempt to authenticate with an incorrect password
    login_resp = requests.post(
        f"{BASE_URL}/login",
        json={"username": username, "password": wrong_password},
        timeout=20,
    )

    # The service should respond with a 401 Unauthorized (or 400 Bad Request) for
    # an incorrect password. Accept either status code as a documented success
    # for this error scenario.
    assert login_resp.status_code in (401, 400), (
        f"Unexpected status code for incorrect password: {login_resp.status_code}"
    )

    # The response body must contain the exact error message 'Incorrect password.'
    assert (
        "Incorrect password." in login_resp.text
    ), f"Expected error message not found: {login_resp.text}"
