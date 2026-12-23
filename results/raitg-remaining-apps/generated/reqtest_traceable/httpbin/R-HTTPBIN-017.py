import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

METHODS = ["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS", "TRACE"]

@pytest.mark.parametrize("method", METHODS)
def test_status_endpoint_accepts_methods(method):
    """
    Test that the /status/<code> endpoint accepts various HTTP methods.
    """
    code = 200  # Use a standard success code for testing
    url = f"{BASE_URL}/status/{code}"
    timeout = 20  # seconds

    if method == "TRACE":
        response = requests.request(method, url, timeout=timeout)
    else:
        request_func = getattr(requests, method.lower())
        response = request_func(url, timeout=timeout)

    # The requirement states that the system shall accept these methods.
    # We interpret "accept" as returning a successful 2xx status code.
    assert 200 <= response.status_code < 300, (
        f"{method} request to {url} returned status code {response.status_code}"
    )

    # Note: The OpenAPI spec does not document the exact response body or
    # whether the server echoes the requested status code. Therefore, we
    # only assert that the response is successful.
