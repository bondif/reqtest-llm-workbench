import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

@pytest.mark.parametrize("endpoint,expected_absolute", [
    ("/redirect/1", False),          # relative URL expected
    ("/absolute-redirect/1", True),  # absolute URL expected
])
def test_redirect_location(endpoint, expected_absolute):
    """
    Test that the service emits the correct type of URL in the Location header
    for redirect endpoints.

    The requirement specifies that /redirect/<n> should emit a relative URL
    and /absolute-redirect/<n> should emit an absolute URL.  The test
    verifies that the Location header is present, that the status code is a
    3xx redirect, and that the URL type matches the expectation.
    """
    url = f"{BASE_URL}{endpoint}"
    # Do not follow redirects so we can inspect the Location header
    response = requests.get(url, allow_redirects=False, timeout=TIMEOUT)

    # The response must be a redirect (any 3xx status code)
    assert 300 <= response.status_code < 400, (
        f"Expected 3xx status code for {endpoint}, got {response.status_code}"
    )

    # The Location header must be present
    assert "Location" in response.headers, (
        f"Location header missing in response for {endpoint}"
    )

    location = response.headers["Location"]

    if expected_absolute:
        # Absolute URL should start with http:// or https://
        assert location.startswith(("http://", "https://")), (
            f"Expected absolute URL for {endpoint}, got {location}"
        )
    else:
        # Relative URL should not start with a scheme
        assert not location.startswith(("http://", "https://")), (
            f"Expected relative URL for {endpoint}, got {location}"
        )
        # The relative URL may start with '/' or be a relative path; we do not
        # enforce a specific format beyond not being absolute.  This is
        # intentional to avoid making assumptions not stated in the requirement.
