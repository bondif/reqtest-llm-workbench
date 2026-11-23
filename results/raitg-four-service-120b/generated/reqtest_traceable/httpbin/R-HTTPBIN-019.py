import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _assert_401_and_basic_auth(response: requests.Response):
    """Assert that the response matches the requirement for missing or wrong Basic auth."""
    assert response.status_code == 401, f"Expected status 401, got {response.status_code}"
    www_auth = response.headers.get("WWW-Authenticate")
    assert www_auth is not None, "Missing WWW-Authenticate header"
    # The header should indicate Basic authentication; case‑insensitive check.
    assert "basic" in www_auth.lower(), f"WWW-Authenticate header does not contain 'Basic': {www_auth}"


def test_missing_basic_auth():
    """
    The system shall respond with HTTP 401 and WWW-Authenticate: Basic when
    Basic‑auth credentials are missing.
    """
    # Uncertainty: the specific endpoint that requires authentication is not documented.
    # Using the root path as a reasonable default.
    resp = requests.get(BASE_URL, timeout=TIMEOUT)
    _assert_401_and_basic_auth(resp)


def test_wrong_basic_auth():
    """
    The system shall respond with HTTP 401 and WWW-Authenticate: Basic when
    Basic‑auth credentials are wrong.
    """
    # Uncertainty: the specific endpoint that requires authentication is not documented.
    # Using the root path as a reasonable default.
    resp = requests.get(BASE_URL, auth=("invalid_user", "invalid_pass"), timeout=TIMEOUT)
    _assert_401_and_basic_auth(resp)
