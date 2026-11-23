import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

@pytest.fixture(scope="module")
def anonymous_session():
    """
    Returns a requests.Session without any authentication credentials.
    """
    return requests.Session()

def test_anonymous_user_redirected_to_login(anonymous_session):
    """
    Requirement: The system shall redirect anonymous users to /auth/login when they attempt GET /<id>/update.
    """
    # Use a unique identifier for the resource; the actual value is not important for the redirect behavior.
    test_id = "test-id-12345"
    endpoint = f"{BASE_URL}/{test_id}/update"

    # Perform the GET request without following redirects to capture the raw response.
    response = anonymous_session.get(endpoint, allow_redirects=False, timeout=TIMEOUT)

    # Assert that the response is a redirect (any 3xx status code is acceptable per HTTP spec).
    assert 300 <= response.status_code < 400, (
        f"Expected a redirect status code (3xx) for anonymous access, got {response.status_code}"
    )

    # Assert that the Location header points to the login page.
    # The specification does not dictate whether the header contains an absolute URL or a relative path,
    # so we check that the expected path appears in the header value.
    location = response.headers.get("Location")
    assert location is not None, "Redirect response missing 'Location' header"
    assert "/auth/login" in location, (
        f"Redirect location does not contain expected login path. Got: {location}"
    )
