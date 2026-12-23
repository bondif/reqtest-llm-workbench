import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

# The endpoint that accepts a username and password for authentication.
# The exact path is not specified in the OpenAPI spec, so we assume a common
# convention. If the real service uses a different path, this test will
# fail, indicating a mismatch between the requirement and the implementation.
LOGIN_ENDPOINT = "/login"

# Unique test data that is guaranteed not to exist in the system.
NONEXISTENT_USERNAME = "nonexistent_user_12345"
# Password is irrelevant for this test; we provide a placeholder.
PLACEHOLDER_PASSWORD = "irrelevant_password"

@pytest.mark.timeout(20)
def test_incorrect_username_error():
    """
    Test that the system returns an 'Incorrect username.' error when a
    username that does not exist is supplied.
    """
    url = f"{BASE_URL}{LOGIN_ENDPOINT}"
    payload = {"username": NONEXISTENT_USERNAME, "password": PLACEHOLDER_PASSWORD}

    try:
        response = requests.post(url, json=payload, timeout=20)
    except requests.exceptions.RequestException as exc:
        pytest.fail(f"Request to {url} failed: {exc}")

    # The requirement does not specify the exact HTTP status code for this
    # error, only that an error message should be rendered. We therefore
    # assert that the response is not a successful 2xx status.
    assert not (200 <= response.status_code < 300), (
        f"Expected a non-success status code for an incorrect username, "
        f"but got {response.status_code}"
    )

    # Attempt to parse the response as JSON; fall back to raw text if parsing fails.
    try:
        content = response.json()
    except ValueError:
        content = response.text

    # The requirement explicitly states that the error message should be
    # 'Incorrect username.'. We assert that this exact string is present
    # in the response content.
    assert (
        "Incorrect username." in str(content)
    ), (
        f"Expected error message 'Incorrect username.' not found in response: {content}"
    )
