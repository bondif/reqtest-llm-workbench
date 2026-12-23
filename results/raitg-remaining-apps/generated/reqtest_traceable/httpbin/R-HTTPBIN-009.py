import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
PATCH_ENDPOINT = f"{BASE_URL}/patch"

@pytest.mark.parametrize(
    "method",
    [
        "GET",
        "POST",
        "PUT",
        "DELETE",
        "HEAD",
        "OPTIONS",
        "TRACE",
    ],
)
def test_patch_endpoint_non_patch_methods_return_405(method):
    """
    The system shall respond with HTTP 405 for methods other than PATCH on /patch.
    """
    response = requests.request(method, PATCH_ENDPOINT, timeout=20)
    assert (
        response.status_code == 405
    ), f"{method} should return 405, got {response.status_code}"
