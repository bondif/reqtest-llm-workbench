import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
ENDPOINT = "/patch"
TIMEOUT = 20  # seconds


@pytest.mark.parametrize(
    "method",
    [
        "GET",
        "POST",
        "PUT",
        "DELETE",
        "HEAD",
        "OPTIONS",
        # Add other HTTP verbs if desired
    ],
)
def test_non_patch_methods_return_405(method):
    """
    The system shall respond with HTTP 405 for methods other than PATCH on /patch.
    """
    url = f"{BASE_URL}{ENDPOINT}"
    response = requests.request(method, url, timeout=TIMEOUT)

    # Assert that the response status code is 405 as required.
    assert response.status_code == 405, f"Expected 405 for {method} on {ENDPOINT}, got {response.status_code}"
