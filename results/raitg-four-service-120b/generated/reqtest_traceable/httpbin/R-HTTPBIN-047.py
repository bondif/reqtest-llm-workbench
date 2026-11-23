import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
SET_COOKIES_ENDPOINT = "/cookies/set"
TIMEOUT = 20  # seconds


def _extract_set_cookie_headers(response: requests.Response) -> list[str]:
    """
    Return a list of raw ``Set-Cookie`` header strings from a ``requests.Response``.
    ``requests`` merges duplicate headers, but the underlying urllib3
    ``HTTPHeaderDict`` preserves them via ``getlist``.
    """
    # Prefer the raw urllib3 header list if available.
    raw_headers = getattr(response, "raw", None)
    if raw_headers is not None and hasattr(raw_headers.headers, "getlist"):
        cookies = raw_headers.headers.getlist("Set-Cookie")
        if cookies:
            return cookies

    # Fallback: use the combined header and split conservatively.
    combined = response.headers.get("Set-Cookie")
    if not combined:
        return []
    # ``Set-Cookie`` values may contain commas (e.g., in Expires), so a simple split
    # on commas is unsafe.  As a best‑effort fallback we split on newline which some
    # servers emit, otherwise return the whole string as a single entry.
    if "\n" in combined:
        return [h.strip() for h in combined.split("\n") if h.strip()]
    return [combined]


def test_set_cookie_one_header_per_pair():
    """
    Verify that the /cookies/set endpoint emits exactly one ``Set-Cookie`` header
    for each ``k=v`` pair supplied via query parameters.
    """
    # Unique test data – each key/value pair should result in its own Set-Cookie header.
    params = {
        "alpha": "123",
        "beta": "456",
        "gamma": "789",
    }

    response = requests.get(
        f"{BASE_URL}{SET_COOKIES_ENDPOINT}",
        params=params,
        timeout=TIMEOUT,
    )

    # NOTE: The OpenAPI spec provided is empty, so no success status code is documented.
    # Therefore we do not assert on ``response.status_code`` here.

    set_cookie_headers = _extract_set_cookie_headers(response)

    # Assert that the number of Set-Cookie headers matches the number of key/value pairs.
    assert len(set_cookie_headers) == len(params), (
        f"Expected {len(params)} Set-Cookie headers, got {len(set_cookie_headers)}"
    )

    # For each supplied pair, assert that a corresponding Set-Cookie header exists.
    for key, value in params.items():
        matching = [
            hdr for hdr in set_cookie_headers if hdr.startswith(f"{key}={value}")
        ]
        assert matching, f"Missing Set-Cookie header for pair {key}={value}"
