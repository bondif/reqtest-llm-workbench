import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

# Test that the service returns the requested status code for all codes 100 through 599.
# Each code is a distinct expected behavior per the requirement.
@pytest.mark.parametrize("code", list(range(100, 600)))
def test_status_code_response(code):
    """GET /status/<code> should return the requested status code."""
    url = f"{BASE_URL}/status/{code}"
    response = requests.get(url, timeout=20)
    assert response.status_code == code, (
        f"Expected status {code} for URL {url}, but got {response.status_code}"
    )
