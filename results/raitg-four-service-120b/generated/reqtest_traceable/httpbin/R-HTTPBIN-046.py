import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


@pytest.mark.parametrize("code", [200, 201, 404, 500])
def test_status_endpoint_returns_requested_code(code):
    """
    The system shall accept POST requests on /status/<code> and return the requested code.
    """
    url = f"{BASE_URL}/status/{code}"
    # The requirement does not specify a request body; we send none.
    response = requests.post(url, timeout=20)
    assert response.status_code == code, f"Expected status {code}, got {response.status_code}"
