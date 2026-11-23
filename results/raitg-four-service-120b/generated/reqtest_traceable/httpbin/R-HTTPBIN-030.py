import pytest
import requests
import urllib.parse
from http.cookies import SimpleCookie

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_set_cookie_and_redirect():
    """
    Verify that GET /cookies/set/<name>/<value> sets a cookie with the given
    name and value and redirects to /cookies.
    """
    # Unique test data (chosen arbitrarily)
    name = "testname123"
    value = "testvalue456"

    url = f"{BASE_URL}/cookies/set/{name}/{value}"
    # Do not follow redirects so we can inspect the immediate response
    response = requests.get(url, timeout=TIMEOUT, allow_redirects=False)

    # The requirement explicitly states a redirect; accept any 3xx status code.
    assert 300 <= response.status_code < 400, (
        f"Expected a redirect (3xx) status code, got {response.status_code}"
    )

    # The redirect must point to /cookies (absolute or relative URL is acceptable)
    location = response.headers.get("Location")
    assert location is not None, "Missing 'Location' header in redirect response"
    parsed_location = urllib.parse.urlparse(location)
    assert parsed_location.path == "/cookies", (
        f"Redirect location path should be '/cookies', got '{parsed_location.path}'"
    )

    # The response must include a Set-Cookie header with the correct name/value.
    set_cookie_header = response.headers.get("Set-Cookie")
    assert set_cookie_header is not None, "Missing 'Set-Cookie' header in response"

    cookie_jar = SimpleCookie()
    cookie_jar.load(set_cookie_header)

    assert name in cookie_jar, f"Cookie named '{name}' not found in Set-Cookie header"
    assert cookie_jar[name].value == value, (
        f"Cookie '{name}' has value '{cookie_jar[name].value}', expected '{value}'"
    )

    # Note: The OpenAPI specification provided is empty, so no documented
    # success status codes are available to assert against. The test therefore
    # relies solely on the explicit requirement.
