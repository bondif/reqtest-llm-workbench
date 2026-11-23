import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds
EXPECTED_ORIGIN = "*"


def _assert_cors_header(response: requests.Response):
    """Assert that Access-Control-Allow-Origin header is present and equals '*'.

    The requirement states this header must be included on *all* responses.
    """
    assert "Access-Control-Allow-Origin" in response.headers, (
        f"Missing Access-Control-Allow-Origin header in response from {response.url}"
    )
    assert response.headers["Access-Control-Allow-Origin"] == EXPECTED_ORIGIN, (
        f"Access-Control-Allow-Origin header value is '{response.headers['Access-Control-Allow-Origin']}' "
        f"but expected '{EXPECTED_ORIGIN}' for {response.url}"
    )


def test_root_get_includes_cors_header():
    """GET request to the service root should include the required CORS header."""
    resp = requests.get(BASE_URL, timeout=TIMEOUT)
    _assert_cors_header(resp)


def test_nonexistent_path_includes_cors_header():
    """A request to an undefined endpoint (expected 404) must still include the CORS header."""
    resp = requests.get(f"{BASE_URL}/this-path-does-not-exist", timeout=TIMEOUT)
    _assert_cors_header(resp)


def test_options_preflight_includes_cors_header():
    """CORS preflight (OPTIONS) request should include the required header."""
    resp = requests.options(BASE_URL, timeout=TIMEOUT)
    _assert_cors_header(resp)


# Note: The OpenAPI specification provided is empty, so we cannot enumerate all
# documented endpoints. The above tests cover typical request methods and
# both successful and error responses to verify the requirement. Additional
# endpoint-specific tests should be added when the API surface is known.
