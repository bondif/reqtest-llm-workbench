import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
ENDPOINT = "/put"
TIMEOUT = 20  # seconds


@pytest.mark.parametrize(
    "method",
    [
        "GET",
        "POST",
        "DELETE",
        "PATCH",
        "OPTIONS",
        "HEAD",
        "TRACE",
        # Add any other HTTP verbs that might be supported by the server
    ],
)
def test_non_put_methods_return_405(method):
    """
    The system shall respond with HTTP 405 for methods other than PUT on /put.
    """
    url = f"{BASE_URL}{ENDPOINT}"
    response = requests.request(method, url, timeout=TIMEOUT)
    assert response.status_code == 405, f"Expected 405 for {method} on {ENDPOINT}, got {response.status_code}"


# Note: The OpenAPI specification provided is empty, so we have no documented
# successful response codes for the PUT operation itself. Therefore, this test
# suite only asserts the requirement‑specific behavior (405 for non‑PUT methods)
# and does not make any assertions about the response of a correct PUT request.
