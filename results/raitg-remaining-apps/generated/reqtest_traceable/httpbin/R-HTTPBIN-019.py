import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

# Assuming the root endpoint requires Basic authentication as per the requirement.
# If the service uses a different endpoint for authentication, adjust the path accordingly.

def test_missing_basic_auth():
    """
    The system should respond with HTTP 401 and a WWW-Authenticate header
    when Basic-auth credentials are missing.
    """
    url = f"{BASE_URL}/"
    response = requests.get(url, timeout=20)
    assert response.status_code == 401, f"Expected 401, got {response.status_code}"
    www_auth = response.headers.get("WWW-Authenticate", "")
    assert www_auth.startswith("Basic"), f"Expected WWW-Authenticate header to start with 'Basic', got '{www_auth}'"

def test_wrong_basic_auth():
    """
    The system should respond with HTTP 401 and a WWW-Authenticate header
    when Basic-auth credentials are wrong.
    """
    url = f"{BASE_URL}/"
    # Use intentionally incorrect credentials
    wrong_auth = ("wrong_user", "wrong_pass")
    response = requests.get(url, auth=wrong_auth, timeout=20)
    assert response.status_code == 401, f"Expected 401, got {response.status_code}"
    www_auth = response.headers.get("WWW-Authenticate", "")
    assert www_auth.startswith("Basic"), f"Expected WWW-Authenticate header to start with 'Basic', got '{www_auth}'"
