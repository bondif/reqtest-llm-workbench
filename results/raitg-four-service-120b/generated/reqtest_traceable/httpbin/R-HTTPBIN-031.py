import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_cookies_set_endpoint():
    """
    Verify that GET /cookies/set sets a cookie for each k=v pair supplied in the query string.
    """
    endpoint = f"{BASE_URL}/cookies/set"
    # Unique test data; using simple alphanumeric values.
    query_params = {
        "alpha": "1",
        "beta": "2",
        "gamma": "test"
    }

    response = requests.get(endpoint, params=query_params, timeout=TIMEOUT)

    # The OpenAPI spec does not document response codes, so accept any 2xx success code.
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # The service is expected to set a cookie for each supplied key/value pair.
    # requests automatically parses Set-Cookie headers into response.cookies.
    for key, expected_value in query_params.items():
        actual_value = response.cookies.get(key)
        assert actual_value is not None, f"Cookie '{key}' was not set in the response."
        assert actual_value == expected_value, (
            f"Cookie '{key}' value mismatch: expected '{expected_value}', got '{actual_value}'."
        )

    # Note: If the service uses a different mechanism (e.g., redirects) to set cookies,
    # this test may need adjustment. The requirement only specifies that cookies be set,
    # not how they are delivered. This uncertainty is recorded as a comment.
