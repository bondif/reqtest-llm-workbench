import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

# NOTE: The endpoint path '/redirect' is inferred from the requirement that the system
# should respond with HTTP 400 when the redirect count is zero or negative. If the actual
# service uses a different path, adjust the URL accordingly.

def test_redirect_count_zero():
    """
    The system shall respond with HTTP 400 when the redirect count is zero.
    """
    url = f"{BASE_URL}/redirect"
    params = {"count": 0}
    response = requests.get(url, params=params, timeout=20)
    assert response.status_code == 400, (
        f"Expected status code 400 for redirect count 0, "
        f"but received {response.status_code}"
    )

def test_redirect_count_negative():
    """
    The system shall respond with HTTP 400 when the redirect count is negative.
    """
    url = f"{BASE_URL}/redirect"
    params = {"count": -1}
    response = requests.get(url, params=params, timeout=20)
    assert response.status_code == 400, (
        f"Expected status code 400 for redirect count -1, "
        f"but received {response.status_code}"
    )
