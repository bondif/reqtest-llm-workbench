import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.parametrize("n", [1, 2, 3])
def test_redirect_chain(n):
    """
    Test that GET /redirect/<n> redirects exactly n times and ends at /get.
    """
    url = f"{BASE_URL}/redirect/{n}"
    # Perform the request with a finite timeout to avoid hanging tests.
    response = requests.get(url, timeout=20)

    # The number of redirects followed by requests is available in response.history.
    redirect_history = response.history
    assert len(redirect_history) == n, (
        f"Expected {n} redirects, but got {len(redirect_history)}."
    )

    # Each redirect response should have a 3xx status code.
    assert all(300 <= r.status_code < 400 for r in redirect_history), (
        "One or more redirect responses did not have a 3xx status code."
    )

    # The final response should be a successful 2xx response.
    assert 200 <= response.status_code < 300, (
        f"Final response status code {response.status_code} is not a 2xx success."
    )

    # The final URL should end with /get.
    assert response.url.endswith("/get"), (
        f"Final URL {response.url} does not end with '/get'."
    )
