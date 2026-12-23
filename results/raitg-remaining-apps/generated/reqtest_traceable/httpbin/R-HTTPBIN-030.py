import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.timeout(30)  # Ensure the test itself does not hang
def test_set_cookie_and_redirect():
    """
    Test that GET /cookies/set/<name>/<value> sets a cookie and redirects to /cookies.
    """
    # Unique test data
    cookie_name = "pytest_cookie"
    cookie_value = "value123"

    # Use a session to capture cookies across redirects
    session = requests.Session()

    # Perform the request with a finite timeout
    response = session.get(
        f"{BASE_URL}/cookies/set/{cookie_name}/{cookie_value}",
        timeout=20,
        allow_redirects=True,
    )

    # The final URL should end with /cookies indicating a redirect to that endpoint
    assert response.url.endswith("/cookies"), (
        f"Expected final URL to end with '/cookies', got {response.url}"
    )

    # The cookie should be present in the session after the request
    actual_value = session.cookies.get(cookie_name)
    assert actual_value == cookie_value, (
        f"Expected cookie '{cookie_name}' to have value '{cookie_value}', "
        f"but got '{actual_value}'"
    )

    # The final response should be a successful 2xx status code
    assert 200 <= response.status_code < 300, (
        f"Expected final status code to be 2xx, got {response.status_code}"
    )

    # If the service does not redirect (i.e., response.history is empty), the test will fail
    assert response.history, (
        "Expected a redirect response, but no redirect history was found."
    )

    # Optionally, verify that the first redirect status code is a typical redirect code
    first_redirect = response.history[0]
    assert first_redirect.status_code in {301, 302, 303, 307, 308}, (
        f"Expected first redirect status code to be a redirect, got {first_redirect.status_code}"
    )
