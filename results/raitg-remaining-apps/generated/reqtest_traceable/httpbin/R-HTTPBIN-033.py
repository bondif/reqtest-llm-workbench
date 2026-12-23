import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
HOST = "127.0.0.1"

def test_cookies_domain_exclusion():
    """
    The system shall not include cookies whose Domain attribute excludes the request host
    when responding to /cookies.
    """
    url = f"{BASE_URL}/cookies"
    response = requests.get(url, timeout=20)

    # Accept any documented 2xx success code
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # Iterate over cookies set by the server
    for cookie in response.cookies:
        # cookie.domain may be None if not set
        if cookie.domain:
            # The cookie's domain must match the request host
            # Accept both "127.0.0.1" and ".127.0.0.1" as matching the host
            assert cookie.domain in ("127.0.0.1", ".127.0.0.1"), (
                f"Cookie with domain '{cookie.domain}' should not be included for host '{HOST}'"
            )
