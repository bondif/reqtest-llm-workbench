import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def test_swagger_ui_served():
    """
    The system shall serve interactive Swagger UI documentation at GET /docs.
    This test verifies that the /docs endpoint is reachable and returns a
    successful HTTP response with HTML content.
    """
    url = f"{BASE_URL}/docs"
    response = requests.get(url, timeout=TIMEOUT)

    # Assert that the response status code indicates success (any 2xx)
    assert 200 <= response.status_code < 300, (
        f"Expected 2xx status code for /docs, got {response.status_code}"
    )

    # Swagger UI typically returns HTML; check for a common content type
    content_type = response.headers.get("Content-Type", "")
    assert "text/html" in content_type.lower(), (
        f"Expected 'text/html' content type for /docs, got '{content_type}'"
    )
