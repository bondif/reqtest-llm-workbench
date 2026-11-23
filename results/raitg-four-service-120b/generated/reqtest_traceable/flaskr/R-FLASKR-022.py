import pytest
import requests
import random

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def _nonexistent_id():
    """Generate an ID that is unlikely to exist."""
    # Using a large random integer reduces the chance of collision with real data.
    return random.randint(1_000_000, 9_999_999)

@pytest.fixture(scope="module")
def nonexistent_id():
    return _nonexistent_id()

@pytest.mark.parametrize("method, path", [
    ("GET", "update"),
    ("POST", "update"),
    ("GET", "delete"),
    ("POST", "delete"),
])
def test_nonexistent_post_returns_404(method, path, nonexistent_id):
    url = f"{BASE_URL}/{nonexistent_id}/{path}"
    if method == "GET":
        response = requests.get(url, timeout=TIMEOUT)
    else:  # POST
        # No payload is defined in the requirement; sending empty JSON.
        response = requests.post(url, json={}, timeout=TIMEOUT)

    # Requirement: system shall respond with HTTP 404 for non‑existent post IDs.
    assert response.status_code == 404, (
        f"Expected 404 for {method} {url} with non‑existent ID, "
        f"got {response.status_code}"
    )
    # Note: OpenAPI spec is empty, so we cannot assert additional response details.
