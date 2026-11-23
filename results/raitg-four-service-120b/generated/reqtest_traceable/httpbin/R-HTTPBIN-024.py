import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_redirect_to_issues_302_and_correct_location():
    """
    Verify that the /redirect-to endpoint issues an HTTP 302 redirect
    to the URL supplied via the 'url' query parameter.
    """
    # Unique test URL to avoid collisions with any cached or default behavior.
    target_url = "http://example.com"

    # Perform the request with a finite timeout to prevent hanging.
    response = requests.get(
        f"{BASE_URL}/redirect-to",
        params={"url": target_url},
        allow_redirects=False,  # We want to inspect the raw redirect response.
        timeout=20,
    )

    # The requirement explicitly states a 302 status code.
    assert response.status_code == 302, f"Expected 302 redirect, got {response.status_code}"

    # The 'Location' header must match the URL we provided.
    location = response.headers.get("Location")
    assert location is not None, "Redirect response missing 'Location' header"
    assert location == target_url, f"Expected Location header to be '{target_url}', got '{location}'"
