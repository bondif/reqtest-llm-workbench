import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"


def test_redirect_1_returns_single_302_to_get():
    """
    Requirement: The system shall respond with a single 302 to /get when /redirect/1 is called.
    """
    url = f"{BASE_URL}/redirect/1"

    # Do not follow redirects automatically so we can inspect the first response.
    response = requests.get(url, allow_redirects=False, timeout=20)

    # Assert that the response is a single 302 redirect.
    assert response.status_code == 302, f"Expected status code 302, got {response.status_code}"

    # The response must contain a Location header pointing to /get.
    assert "Location" in response.headers, "Missing 'Location' header in redirect response"

    location = response.headers["Location"]

    # Accept both absolute and relative URLs that resolve to /get.
    # Uncertainty: the exact form of the Location header (absolute vs relative) is not specified.
    # We therefore check that the path component ends with '/get'.
    assert location.endswith("/get"), f"Location header does not point to '/get': {location}"
