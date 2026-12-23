import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
REDIRECT_ENDPOINT = f"{BASE_URL}/redirect-to"

# Status codes that the system must honour according to the requirement
STATUS_CODES = [301, 302, 303, 307, 308]

@pytest.mark.parametrize("status_code", STATUS_CODES)
def test_redirect_status_code_honoured(status_code):
    """
    Test that the /redirect-to endpoint honours the 'status_code' query parameter
    for each of the required 3xx status codes.
    """
    params = {"status_code": status_code}
    response = requests.get(REDIRECT_ENDPOINT, params=params, timeout=20)

    # The system should return the exact status code requested
    assert response.status_code == status_code, (
        f"Expected status code {status_code} but got {response.status_code}"
    )

    # The response should be a redirect (3xx). This is implied by the status code,
    # but we assert it explicitly to catch any unexpected non-redirect behaviour.
    assert 300 <= response.status_code < 400, (
        f"Expected a 3xx redirect status code, got {response.status_code}"
    )

    # The service should provide a 'Location' header for redirects.
    # This is typical behaviour for redirect responses, but not explicitly
    # documented in the requirement. We include it as a safety check.
    assert "Location" in response.headers, (
        "Redirect response missing 'Location' header"
    )
