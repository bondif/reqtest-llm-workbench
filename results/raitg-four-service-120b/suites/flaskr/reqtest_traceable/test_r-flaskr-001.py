import requests
import pytest
from urllib.parse import urljoin

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_root_returns_html_page():
    """
    Requirement: The system shall respond to GET / with an HTML page
    listing all posts ordered by created descending.

    Assertions:
    1. The response status code is a successful 2xx code.
    2. The Content‑Type header indicates an HTML document.
    3. (Ordering verification) – Not implemented because the API for
       creating posts and the HTML structure are unspecified.
    """
    url = urljoin(BASE_URL, "/")
    response = requests.get(url, timeout=TIMEOUT)

    # 1. Successful status code (any 2xx)
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # 2. Content‑Type header should contain 'text/html'
    content_type = response.headers.get("Content-Type", "")
    assert "text/html" in content_type.lower(), f"Expected HTML content type, got: {content_type}"

    # 3. Verify ordering of posts – cannot be asserted without knowledge of
    #    how posts are created and how they appear in the HTML.
    #    This comment records the uncertainty per the traceability constraint.
