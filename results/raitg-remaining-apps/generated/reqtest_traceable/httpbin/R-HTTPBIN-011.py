import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.parametrize(
    "method",
    ["GET", "POST", "PUT", "PATCH", "OPTIONS", "HEAD"],
)
def test_delete_endpoint_405_for_non_delete_methods(method):
    """
    The system shall respond with HTTP 405 for methods other than DELETE on /delete.
    """
    url = f"{BASE_URL}/delete"
    # Use a simple JSON payload for methods that typically accept a body
    json_payload = {"test": "data"} if method in {"POST", "PUT", "PATCH"} else None
    response = requests.request(method, url, timeout=20, json=json_payload)
    assert (
        response.status_code == 405
    ), f"{method} should return 405, got {response.status_code}"

# Note: The requirement does not specify the status code for DELETE, so we do not assert on it.
# If the service incorrectly returns 405 for DELETE, this test will not catch it, as that is outside the stated requirement.
