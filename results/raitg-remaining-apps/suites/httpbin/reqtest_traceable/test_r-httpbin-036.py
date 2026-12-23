import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_undefined_route_returns_404():
    """
    The system shall respond with HTTP 404 for any path not matching a defined route.
    """
    # Use a path that is unlikely to be defined. Since the OpenAPI spec is empty,
    # we assume no routes are defined, so any path should return 404.
    # If the service defines routes, this test may need to be adjusted to use
    # a truly undefined path.
    path = "/this-path-does-not-exist"
    url = f"{BASE_URL}{path}"
    response = requests.get(url, timeout=20)
    assert response.status_code == 404, f"Expected 404 for undefined route, got {response.status_code}"
