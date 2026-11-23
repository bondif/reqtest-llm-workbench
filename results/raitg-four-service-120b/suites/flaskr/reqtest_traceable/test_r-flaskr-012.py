import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_anonymous_user_is_redirected_to_login():
    """
    Requirement: The system shall redirect anonymous users to /auth/login when they attempt GET /create.
    """
    url = f"{BASE_URL}/create"

    # Perform the request without following redirects to inspect the raw response.
    response = requests.get(url, allow_redirects=False, timeout=TIMEOUT)

    # Assert that the response is a redirect (any 3xx status code is acceptable).
    assert 300 <= response.status_code < 400, (
        f"Expected a redirect (3xx) status code, got {response.status_code}"
    )

    # Assert that a Location header is present.
    assert "Location" in response.headers, "Redirect response missing 'Location' header"

    location = response.headers["Location"]

    # The requirement specifies redirection to '/auth/login'.
    # The exact form (absolute URL vs. relative path) is not documented, so we check that the path ends with the expected suffix.
    # Uncertainty: whether query parameters or a trailing slash might be included; we only assert the suffix.
    assert location.rstrip("/").endswith("/auth/login"), (
        f"Redirect location does not point to '/auth/login': {location}"
    )
