import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

# Unique test data
ENV_HEADER = "X-Test-Env"
ENV_VALUE = "testvalue"

# The /headers endpoint is expected to return a JSON object mapping header names to values.
# This assumption is necessary to interpret the response; if the service returns a different
# format, the test may need to be adapted accordingly.

def _get_headers_response(show_env: bool = False):
    """
    Helper to perform a GET request to /headers with optional show_env query parameter.
    Returns the parsed JSON response.
    """
    params = {"show_env": "1"} if show_env else {}
    response = requests.get(
        f"{BASE_URL}/headers",
        headers={ENV_HEADER: ENV_VALUE},
        params=params,
        timeout=20,
    )
    # Ensure the request succeeded
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"
    try:
        return response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

def test_env_header_omitted_when_show_env_not_set():
    """
    The system shall omit environment-controlled internal headers (X-*-Env prefix)
    from /headers unless show_env=1 is set.
    """
    data = _get_headers_response(show_env=False)
    # Header names may be returned in original case or lower-case; check both.
    assert ENV_HEADER not in data and ENV_HEADER.lower() not in data, (
        f"Header {ENV_HEADER} was found in response when show_env not set"
    )

def test_env_header_included_when_show_env_set():
    """
    When show_env=1 is set, the system shall include environment-controlled internal headers
    (X-*-Env prefix) in the /headers response.
    """
    data = _get_headers_response(show_env=True)
    # Retrieve the header value in a case-insensitive manner
    value = data.get(ENV_HEADER) or data.get(ENV_HEADER.lower())
    assert value is not None, (
        f"Header {ENV_HEADER} was not found in response when show_env=1"
    )
    assert value == ENV_VALUE, (
        f"Header {ENV_HEADER} value mismatch: expected {ENV_VALUE}, got {value}"
    )
