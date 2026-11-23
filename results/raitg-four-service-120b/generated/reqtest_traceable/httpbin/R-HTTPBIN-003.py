import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
ENDPOINT = "/get"
FULL_URL = f"{BASE_URL}{ENDPOINT}"
TIMEOUT = 20  # seconds

# List of HTTP methods that are not GET.
# HEAD is included because it is a distinct method from GET.
NON_GET_METHODS = ["POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS", "TRACE"]

@pytest.mark.parametrize("method", NON_GET_METHODS)
def test_non_get_requests_return_405(method):
    """
    The system shall respond with HTTP 405 Method Not Allowed for any non-GET request to /get.
    """
    response = requests.request(method, FULL_URL, timeout=TIMEOUT)
    assert response.status_code == 405, (
        f"Expected 405 for {method} request to {ENDPOINT}, "
        f"got {response.status_code}"
    )
