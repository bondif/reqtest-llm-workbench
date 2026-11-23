import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _extract_set_cookie_headers(response: requests.Response) -> list[str]:
    """
    Return a list of raw ``Set-Cookie`` header strings from the response.
    ``requests`` may combine multiple ``Set-Cookie`` headers into a single
    comma‑separated string, so we split on commas that are followed by a space
    and a token that looks like a cookie name (i.e., ``<name>=``).
    """
    raw = response.headers.get("Set-Cookie")
    if not raw:
        return []
    # Simple split that works for most cases; if the server sends commas inside
    # cookie values they are usually quoted, which this split will keep together.
    parts = [h.strip() for h in raw.split(",") if h.strip()]
    # Re‑join parts that belong to the same cookie (detect by presence of '=').
    cookies: list[str] = []
    buffer = ""
    for part in parts:
        if "=" in part and not buffer:
            buffer = part
        elif "=" in part and buffer:
            # start of a new cookie
            cookies.append(buffer)
            buffer = part
        else:
            # continuation of attributes for the current cookie
            buffer = f"{buffer}, {part}"
    if buffer:
        cookies.append(buffer)
    return cookies


def test_session_cookie_httponly():
    """
    Verify that the service sets the HttpOnly attribute on at least one
    session cookie. The requirement states: *The system shall set HttpOnly
    on the session cookie*.
    """
    # NOTE: The OpenAPI spec provided is empty, so we do not have a documented
    # endpoint that is guaranteed to issue a session cookie. We assume that a
    # request to the root path (\"/\") will trigger session creation if the
    # service uses cookie‑based sessions. Adjust the endpoint as needed for
    # the actual implementation.
    response = requests.get(f"{BASE_URL}/", timeout=TIMEOUT)

    # Extract all Set-Cookie header strings.
    set_cookie_headers = _extract_set_cookie_headers(response)

    # There must be at least one Set-Cookie header.
    assert set_cookie_headers, "No Set-Cookie header found in the response."

    # At least one cookie must contain the HttpOnly attribute.
    httponly_present = any("httponly" in cookie.lower() for cookie in set_cookie_headers)
    assert httponly_present, "Session cookie does not have the HttpOnly attribute."
