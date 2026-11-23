import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
ENDPOINT = "/redirect-to"
TIMEOUT = 20  # seconds


def is_success_status(code: int) -> bool:
    """Return True if the HTTP status code is a 2xx success code."""
    return 200 <= code <= 299


@pytest.mark.parametrize(
    "method",
    [
        "POST",
        "PUT",
        "DELETE",
        "PATCH",
        "TRACE",
    ],
)
def test_redirect_to_accepts_various_methods(method):
    """
    The system shall accept POST, PUT, DELETE, PATCH, and TRACE on /redirect-to.
    This test asserts that each method receives a successful (2xx) response.
    """
    url = f"{BASE_URL}{ENDPOINT}"

    # Use the generic request interface for all methods, including TRACE.
    response = requests.request(method, url, timeout=TIMEOUT)

    # Assert that the response status code indicates success (any 2xx).
    assert is_success_status(response.status_code), (
        f"Expected a 2xx response for {method} on {ENDPOINT}, "
        f"got {response.status_code}"
    )
