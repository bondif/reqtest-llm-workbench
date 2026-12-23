import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
ENDPOINT = "/redirect-to"

@pytest.mark.parametrize(
    "method",
    ["POST", "PUT", "DELETE", "PATCH", "TRACE"],
)
def test_redirect_to_accepts_methods(method):
    """
    Verify that the /redirect-to endpoint accepts the HTTP methods
    POST, PUT, DELETE, PATCH, and TRACE and returns a 2xx status code.
    """
    url = f"{BASE_URL}{ENDPOINT}"
    # Use a unique JSON payload for each method to avoid caching or
    # accidental request deduplication by the server.
    payload = {"method": method, "data": f"unique-{method.lower()}"}

    # Send the request with a finite timeout to prevent hanging tests.
    response = requests.request(method, url, json=payload, timeout=20)

    # The OpenAPI specification does not document the response body,
    # so we only assert that the status code indicates success.
    assert 200 <= response.status_code < 300, (
        f"Expected a 2xx status code for {method} on {ENDPOINT}, "
        f"but received {response.status_code} with body: {response.text}"
    )
