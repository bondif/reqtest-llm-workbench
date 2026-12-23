import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def _get(url: str) -> requests.Response:
    """Helper to perform a GET request with a 20-second timeout."""
    return requests.get(url, timeout=20)

def test_basic_auth_success():
    """
    The system should route /basic-auth/<user>/<passwd> when both segments are provided.
    """
    user = "alice"
    passwd = "wonderland"
    url = f"{BASE_URL}/basic-auth/{user}/{passwd}"
    response = _get(url)
    # Accept any documented 2xx success code; here we simply check for a 2xx status.
    assert 200 <= response.status_code < 300, (
        f"Expected a successful 2xx response, got {response.status_code}"
    )

@pytest.mark.parametrize(
    "url",
    [
        # Missing password segment
        f"{BASE_URL}/basic-auth/alice/",
        # Missing user segment
        f"{BASE_URL}/basic-auth//wonderland",
        # Missing both segments
        f"{BASE_URL}/basic-auth/",
    ],
)
def test_basic_auth_missing_segments(url):
    """
    The system should not route /basic-auth/<user>/<passwd> when either or both segments are missing.
    """
    response = _get(url)
    # The OpenAPI spec does not document the exact status code for these cases.
    # We only assert that the response is not a successful 2xx code.
    assert not (200 <= response.status_code < 300), (
        f"Expected a non-2xx response for missing segments, got {response.status_code}"
    )
