import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

# The requirement specifies that any HTTP method other than POST on /post
# must return a 405 Method Not Allowed response.  Each method is tested
# explicitly to satisfy the traceability constraint.

@pytest.mark.parametrize(
    "method",
    ["GET", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"],
)
def test_methods_other_than_post_return_405(method):
    """
    Verify that non-POST methods on /post return HTTP 405.
    """
    url = f"{BASE_URL}/post"
    response = requests.request(method, url, timeout=20)
    assert response.status_code == 405, (
        f"Expected 405 for {method} on /post, got {response.status_code}"
    )

# Optional: confirm that POST is allowed and returns a successful 2xx status.
# This is not explicitly required by the specification but is a reasonable
# sanity check for a conforming service.

def test_post_success():
    """
    Verify that POST on /post returns a successful 2xx status code.
    """
    url = f"{BASE_URL}/post"
    # Use unique test data to avoid accidental caching or idempotency issues.
    payload = {"unique_test_key": "unique_test_value"}
    response = requests.post(url, json=payload, timeout=20)
    assert 200 <= response.status_code < 300, (
        f"Expected 2xx for POST on /post, got {response.status_code}"
    )
