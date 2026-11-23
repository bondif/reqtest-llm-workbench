import pytest
import requests
from urllib.parse import urlparse

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _parse_set_cookie_header(header: str) -> dict:
    """
    Parse a single Set-Cookie header into its attributes.

    Returns a dict with attribute names (lower‑cased) as keys.
    The cookie name/value pair is stored under the key '' (empty string).
    """
    parts = header.split(";")
    attrs = {}
    # First part is the cookie name/value
    attrs[""] = parts[0].strip()
    for part in parts[1:]:
        if "=" in part:
            name, value = part.split("=", 1)
            attrs[name.strip().lower()] = value.strip()
        else:
            # Flag attributes like Secure, HttpOnly
            attrs[part.strip().lower()] = True
    return attrs


@pytest.fixture(scope="module")
def request_host():
    """Extract the host part of the base URL (e.g., '127.0.0.1')."""
    return urlparse(BASE_URL).hostname


def test_cookies_domain_attribute(request_host):
    """
    The system shall not include cookies whose Domain attribute excludes the request host
    when responding to /cookies.
    """
    url = f"{BASE_URL}/cookies"
    response = requests.get(url, timeout=TIMEOUT)

    # Collect all Set-Cookie headers; urllib3 (used by requests) stores them in raw.headers
    set_cookie_headers = []
    if hasattr(response.raw, "headers") and hasattr(response.raw.headers, "getlist"):
        set_cookie_headers = response.raw.headers.getlist("Set-Cookie")
    else:
        # Fallback: requests may combine multiple Set-Cookie headers into a single comma‑separated string.
        combined = response.headers.get("Set-Cookie")
        if combined:
            # Split on commas only if they are not within quotes (simplified heuristic)
            # This may not be perfect for complex cookie values, but suffices for typical cases.
            set_cookie_headers = [h.strip() for h in combined.split(",") if h.strip()]

    # If there are no Set-Cookie headers, the requirement is trivially satisfied.
    if not set_cookie_headers:
        return

    for header in set_cookie_headers:
        attrs = _parse_set_cookie_header(header)
        domain = attrs.get("domain")
        if domain is not None:
            # The requirement states that cookies whose Domain attribute excludes the request host
            # must not be included. We interpret "excludes" as not being an exact match to the request host.
            # Uncertainty: whether sub‑domains (e.g., .example.com) that still include the host are allowed.
            # Here we enforce an exact match to the request host.
            assert domain == request_host, (
                f"Cookie with Domain='{domain}' was returned from /cookies, "
                f"but the request host is '{request_host}'."
            )
