import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

# Note: The exact endpoint path is assumed to be /status/{code} based on typical patterns;
# adjust the path if the service uses a different route.
def test_status_code_path_invalid_integer_returns_400():
    """
    The system shall return HTTP 400 when the status code path segment is not a valid integer.
    """
    # Use a non-integer path segment to trigger validation error
    url = f"{BASE_URL}/status/invalid"
    response = requests.get(url, timeout=20)
    assert response.status_code == 400, (
        f"Expected 400 for non-integer status code path, got {response.status_code}"
    )
