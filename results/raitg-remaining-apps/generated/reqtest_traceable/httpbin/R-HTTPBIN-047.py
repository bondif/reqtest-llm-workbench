import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
COOKIE_ENDPOINT = f"{BASE_URL}/cookies/set"
TIMEOUT = 20  # seconds


def _get_set_cookie_headers(response: requests.Response):
    """
    Retrieve all Set-Cookie headers from the raw HTTP response.
    """
    # urllib3's HTTPHeaderDict preserves multiple headers with the same name.
    return response.raw.headers.get_all("Set-Cookie") or []


def _assert_cookie_headers(params, set_cookie_headers):
    """
    Assert that each key=value pair in params has a corresponding Set-Cookie header.
    """
    # The number of Set-Cookie headers must match the number of key/value pairs.
    assert len(set_cookie_headers) == len(params), (
        f"Expected {len(params)} Set-Cookie headers, got {len(set_cookie_headers)}"
    )
    # Each header must contain the correct key=value substring.
    for key, value in params.items():
        # The header may contain additional attributes after the key=value pair.
        assert any(f"{key}={value}" in header for header in set_cookie_headers), (
            f"Missing Set-Cookie header for {key}={value}"
        )
    # No additional Set-Cookie headers should be present.
    # (Already ensured by the length check above)


@pytest.mark.parametrize(
    "params",
    [
        {"testcookie_single": "value1"},
        {"testcookie_multi1": "value1", "testcookie_multi2": "value2"},
    ],
)
def test_set_cookie_headers_per_pair(params):
    """
    The system shall emit one Set-Cookie header per k=v pair passed to /cookies/set.
    """
    response = requests.get(COOKIE_ENDPOINT, params=params, timeout=TIMEOUT)
    # Accept any 2xx success code; the specification does not mandate a specific one.
    assert 200 <= response.status_code < 300, (
        f"Unexpected status code: {response.status_code}"
    )
    set_cookie_headers = _get_set_cookie_headers(response)
    _assert_cookie_headers(params, set_cookie_headers)

# Note: The order of Set-Cookie headers is not guaranteed by the specification,
# so the test does not assert any particular ordering.  It only verifies that
# the correct number of headers are present and that each contains the expected
# key/value pair.  Additional cookie attributes (Path, Domain, Expires, etc.)
# are intentionally ignored, as they are not part of the requirement.
