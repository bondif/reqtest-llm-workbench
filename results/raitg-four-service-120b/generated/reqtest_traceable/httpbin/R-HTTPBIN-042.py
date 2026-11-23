import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def get_redirect_response(path: str) -> requests.Response:
    """
    Helper to perform a GET request without following redirects,
    returning the raw response.
    """
    url = f"{BASE_URL}{path}"
    return requests.get(url, allow_redirects=False, timeout=TIMEOUT)


@pytest.mark.parametrize("n", [1, 5, 42])
def test_relative_redirect_emits_relative_url(n):
    """
    The system shall emit relative URLs on /redirect/<n>.
    """
    resp = get_redirect_response(f"/redirect/{n}")

    # Expect a redirect status code (any 3xx). The OpenAPI spec does not document
    # the exact code, so we accept any 3xx response.
    assert 300 <= resp.status_code < 400, f"Expected a 3xx redirect, got {resp.status_code}"

    # The Location header must be present.
    assert "Location" in resp.headers, "Redirect response missing Location header"

    location = resp.headers["Location"]

    # The emitted URL should be relative (i.e., not start with a scheme).
    # Uncertainty: the exact format of the relative URL is not specified;
    # we only assert that it does not start with "http://" or "https://".
    assert not location.lower().startswith(("http://", "https://")), (
        f"Expected relative URL in Location header, got absolute URL: {location}"
    )
    # It is reasonable for a relative redirect to start with '/'.
    # If the service uses a different relative format, this assertion may need adjustment.
    assert location.startswith("/") or not location.startswith("http"), (
        f"Location header does not appear to be a relative URL: {location}"
    )


@pytest.mark.parametrize("n", [2, 7, 99])
def test_absolute_redirect_emits_absolute_url(n):
    """
    The system shall emit absolute URLs on /absolute-redirect/<n>.
    """
    resp = get_redirect_response(f"/absolute-redirect/{n}")

    # Expect a redirect status code (any 3xx). The OpenAPI spec does not document
    # the exact code, so we accept any 3xx response.
    assert 300 <= resp.status_code < 400, f"Expected a 3xx redirect, got {resp.status_code}"

    # The Location header must be present.
    assert "Location" in resp.headers, "Redirect response missing Location header"

    location = resp.headers["Location"]

    # The emitted URL should be absolute (i.e., start with a scheme).
    # Uncertainty: the exact scheme (http vs https) and host are not specified;
    # we only assert that it starts with a scheme.
    assert location.lower().startswith(("http://", "https://")), (
        f"Expected absolute URL in Location header, got relative URL: {location}"
    )
