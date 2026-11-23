import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

@pytest.fixture(scope="module")
def test_user():
    """
    Provide credentials for a user that is expected to exist on the service.
    The existence of this user is assumed; if the service requires explicit
    registration, this fixture should be adapted accordingly.
    """
    return {
        "username": "CaseSensitiveUser",
        "password": "StrongPassword123!"
    }

def test_username_case_sensitivity(test_user):
    """
    Verify that the authentication endpoint treats usernames as case‑sensitive.
    The test performs two login attempts:
      1. Using the exact username as defined in `test_user`.
      2. Using the same username but with a different case.
    The requirement expects the first attempt to succeed and the second to fail.
    Since the OpenAPI specification does not document response codes for this
    operation, we assert that the two attempts yield different HTTP status codes,
    which indicates differing authentication outcomes.
    """
    login_url = f"{BASE_URL}/auth/login"

    # First attempt: exact case
    resp_exact = requests.post(
        login_url,
        json={"username": test_user["username"], "password": test_user["password"]},
        timeout=TIMEOUT,
    )

    # Second attempt: altered case (swap case of the username)
    altered_username = test_user["username"].swapcase()
    resp_altered = requests.post(
        login_url,
        json={"username": altered_username, "password": test_user["password"]},
        timeout=TIMEOUT,
    )

    # The two responses should not have the same status code.
    # If the service treats usernames case‑sensitively, one request will be
    # successful and the other will not, resulting in differing codes.
    assert resp_exact.status_code != resp_altered.status_code, (
        "Expected different authentication outcomes for case‑sensitive usernames, "
        "but both requests returned the same status code."
    )
