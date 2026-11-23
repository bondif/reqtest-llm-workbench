import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
ENDPOINT = "/post"
FULL_URL = f"{BASE_URL}{ENDPOINT}"
TIMEOUT = 20  # seconds


@pytest.mark.parametrize("method", ["GET", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"])
def test_non_post_methods_return_405(method):
    """
    The system shall respond with HTTP 405 for methods other than POST on /post.
    """
    response = requests.request(method, FULL_URL, timeout=TIMEOUT)
    assert response.status_code == 405, f"Expected 405 for {method} on {ENDPOINT}, got {response.status_code}"


def test_post_method_is_not_405():
    """
    Verify that POST does not return 405 (the requirement only restricts non‑POST methods).
    """
    # Using a minimal payload; the exact content is not specified in the requirement.
    response = requests.post(FULL_URL, json={"test": "data"}, timeout=TIMEOUT)
    # Uncertainty: the expected successful status code is not documented; accept any non‑405 code.
    assert response.status_code != 405, f"POST unexpectedly returned 405 on {ENDPOINT}"
