import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def get_redirect(n: int) -> requests.Response:
    """
    Send a GET request to /redirect/<n> with a 20-second timeout.
    """
    url = f"{BASE_URL}/redirect/{n}"
    return requests.get(url, timeout=20)

@pytest.mark.parametrize("n", [1, 15, 30])
def test_redirect_accepts_valid_n(n):
    """
    The system shall accept /redirect/<n> with n in the range 1..30 inclusive.
    """
    response = get_redirect(n)
    # Acceptable responses are any documented 2xx status code.
    assert 200 <= response.status_code < 300, (
        f"Expected 2xx status code for n={n}, got {response.status_code}"
    )

@pytest.mark.parametrize("n", [31, 100])
def test_redirect_rejects_invalid_n(n):
    """
    The system shall reject values above 30.
    """
    response = get_redirect(n)
    # The exact rejection status code is not specified in the OpenAPI spec.
    # We only assert that the response is not a successful 2xx code.
    assert not (200 <= response.status_code < 300), (
        f"Expected non-2xx status code for n={n}, got {response.status_code}"
    )
    # If the service returns a specific error code (e.g., 400 or 404),
    # the test will still pass because it is not a 2xx code.
