import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

# The requirement specifies that any HTTP method other than PUT on /put
# must result in a 405 Method Not Allowed response.  No other behavior
# is asserted here, as it is not documented in the specification.

@pytest.mark.parametrize(
    "method",
    [
        "GET",
        "POST",
        "DELETE",
        "PATCH",
        "HEAD",
        "OPTIONS",
    ],
)
def test_put_endpoint_rejects_non_put_methods(method):
    """
    Verify that the /put endpoint returns 405 for all methods except PUT.
    """
    url = f"{BASE_URL}/put"
    # No request body or headers are required for this test.
    response = requests.request(method, url, timeout=20)
    assert (
        response.status_code == 405
    ), f"{method} should return 405, got {response.status_code}"
