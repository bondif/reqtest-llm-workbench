import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_redirect_1_returns_single_302_to_get():
    """
    The system shall respond with a single 302 to /get when /redirect/1 is called.
    """
    url = f"{BASE_URL}/redirect/1"
    # Do not follow redirects so we can inspect the 302 response directly
    response = requests.get(url, allow_redirects=False, timeout=20)

    # Assert that the response status code is 302
    assert response.status_code == 302, (
        f"Expected status code 302, got {response.status_code}"
    )

    # Assert that the Location header is present
    location = response.headers.get("Location")
    assert location is not None, "Missing 'Location' header in 302 response"

    # The Location header should point to /get. It may be absolute or relative.
    # Accept either form that ends with '/get'.
    assert location.endswith("/get") or location == "/get", (
        f"Unexpected redirect location: {location}"
    )
    # Note: If the service uses a different redirect target or a different status code,
    # this test will fail, indicating a defect in the implementation.
