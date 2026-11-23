import pytest
import requests
import datetime
import email.utils
from http.cookies import SimpleCookie

BASE_URL = "http://127.0.0.1:8000"


def _parse_set_cookie(header: str) -> SimpleCookie:
    """Parse a single Set-Cookie header into a SimpleCookie object."""
    cookie = SimpleCookie()
    cookie.load(header)
    return cookie


def _is_cookie_expired(cookie_attrs) -> bool:
    """
    Determine if a cookie is being expired.

    The test accepts either:
    - Max-Age=0
    - Expires attribute set to a date/time in the past
    """
    # Max-Age takes precedence
    if "max-age" in cookie_attrs:
        try:
            if int(cookie_attrs["max-age"]) == 0:
                return True
        except ValueError:
            pass

    # Fallback to Expires attribute
    if "expires" in cookie_attrs:
        try:
            exp_dt = email.utils.parsedate_to_datetime(cookie_attrs["expires"])
            # Compare against current UTC time
            return exp_dt <= datetime.datetime.now(datetime.timezone.utc)
        except Exception:
            pass

    return False


def test_cookies_delete_expires_and_redirect():
    """
    The system shall expire cookies named in the query string of GET /cookies/delete
    and redirect to /cookies.
    """
    # Use unique cookie names for the test
    cookie_names = ["testcookie_one", "testcookie_two"]
    params = [("name", n) for n in cookie_names]

    # Perform the request without following redirects
    resp = requests.get(
        f"{BASE_URL}/cookies/delete",
        params=params,
        timeout=20,
        allow_redirects=False,
    )

    # 1️⃣ Assert that the response is a redirect (any 3xx code)
    assert 300 <= resp.status_code < 400, f"Expected a 3xx redirect, got {resp.status_code}"

    # 2️⃣ Assert that the Location header points to /cookies
    location = resp.headers.get("Location")
    assert location is not None, "Missing Location header in redirect response"
    # Uncertainty: the service might return an absolute URL; we only require it ends with '/cookies'
    assert location.rstrip("/").endswith("/cookies"), f"Redirect location should end with /cookies, got {location}"

    # 3️⃣ Collect all Set-Cookie headers (requests' HTTPHeaderDict supports getlist)
    set_cookie_headers = resp.headers.getlist("Set-Cookie")

    # 4️⃣ For each cookie name supplied, ensure a Set-Cookie header exists that expires it
    for name in cookie_names:
        matching_headers = [h for h in set_cookie_headers if h.startswith(f"{name}=")]
        assert matching_headers, f"No Set-Cookie header found for cookie '{name}'"

        # At least one of the matching headers must indicate expiration
        expired = any(
            _is_cookie_expired(_parse_set_cookie(h)[name])
            for h in matching_headers
        )
        assert expired, f"Cookie '{name}' was not expired in its Set-Cookie header(s): {matching_headers}"
