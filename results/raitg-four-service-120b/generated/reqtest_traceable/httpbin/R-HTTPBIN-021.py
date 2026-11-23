import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request


@pytest.mark.parametrize("n", [0, 1, 3, 5])
def test_redirect_n_times_ends_at_get(n):
    """
    Verify that GET /redirect/<n> performs exactly n HTTP redirects
    and that the final destination URL ends with '/get'.
    """
    url = f"{BASE_URL}/redirect/{n}"
    response = requests.get(url, timeout=TIMEOUT, allow_redirects=True)

    # The number of intermediate responses (redirects) should equal n
    assert len(response.history) == n, (
        f"Expected {n} redirects, got {len(response.history)}"
    )

    # The final URL after following redirects should end with '/get'
    final_path = response.url.replace(BASE_URL, "")
    assert final_path.rstrip("/") == "/get", (
        f"Final URL after redirects should be '/get', got '{final_path}'"
    )

    # Uncertainty: the specification does not document the expected
    # success status code for the final GET /get endpoint, so we do not
    # assert a particular 2xx code here. Any successful response is
    # considered acceptable. If needed, additional assertions can be
    # added once the API contract is clarified.
