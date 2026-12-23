import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_session_cookie_is_signed():
    """
    Test that the service sets a signed session cookie.
    The test assumes that the cookie value contains a dot ('.') separating the
    payload from its signature, which is a common pattern for signed cookies.
    This is a heuristic; the exact format may vary depending on the framework.
    """
    try:
        response = requests.get(BASE_URL, timeout=20)
    except requests.exceptions.RequestException as e:
        pytest.fail(f"Request to {BASE_URL} failed: {e}")

    # Accept any 2xx success code
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # The response should set at least one cookie
    assert "Set-Cookie" in response.headers, "No Set-Cookie header found in response"

    cookies = response.cookies
    assert len(cookies) > 0, "No cookies were set by the server"

    # Check each cookie for non-empty value and presence of a dot ('.')
    for cookie in cookies:
        assert cookie.value, f"Cookie '{cookie.name}' has an empty value"
        # Heuristic: signed cookies often contain a dot separating payload and signature
        assert "." in cookie.value, (
            f"Cookie '{cookie.name}' value does not contain a dot, "
            "which may indicate it is not signed"
        )
    # Note: This test does not verify that the signature matches the SECRET_KEY,
    # as the key is not accessible in this test environment. It only checks
    # for the presence of a dot in the cookie value, which is a common indicator
    # of signing.
