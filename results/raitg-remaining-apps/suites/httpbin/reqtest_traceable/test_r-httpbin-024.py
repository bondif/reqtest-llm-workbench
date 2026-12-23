import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
ENDPOINT = "/redirect-to"

def test_redirect_to_returns_302_with_correct_location():
    """
    Test that the /redirect-to endpoint issues an HTTP 302 redirect
    to the URL specified by the 'url' query parameter.
    """
    # Unique test data: a target URL that is unlikely to be cached or pre-configured
    target_url = "https://example.com/test?param=123"

    # Perform the request with redirects disabled so we can inspect the 302 response
    response = requests.get(
        f"{BASE_URL}{ENDPOINT}",
        params={"url": target_url},
        allow_redirects=False,
        timeout=20,
    )

    # Assert that the response status code is 302 (Found)
    assert response.status_code == 302, (
        f"Expected status code 302, got {response.status_code}"
    )

    # Assert that the 'Location' header is present
    assert "Location" in response.headers, (
        "Response missing 'Location' header for redirect"
    )

    # Assert that the 'Location' header matches the target URL exactly
    # Note: Some servers may percent-encode the URL; if that occurs, the test
    # would need to decode the header before comparison. For a conforming
    # implementation, the header should match the original string.
    assert response.headers["Location"] == target_url, (
        f"Expected redirect location '{target_url}', got '{response.headers['Location']}'"
    )
