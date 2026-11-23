import pytest
import requests
from urllib.parse import quote

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def is_success_status(code: int) -> bool:
    """Return True for any documented 2xx success code.
    Since the OpenAPI spec is empty, we accept any 2xx response."""
    return 200 <= code < 300


@pytest.fixture(scope="module")
def session():
    """Provide a requests session for reuse."""
    with requests.Session() as s:
        yield s


def test_percent_decode_cookies_set_path(session):
    """
    The system shall percent-decode the <name> and <value> path segments in
    /cookies/set/<name>/<value>.
    """
    # Unique test data with characters that require percent‑encoding.
    raw_name = "my name"
    raw_value = "val/ue"

    # Encode each segment as it would appear in the URL.
    encoded_name = quote(raw_name, safe="")
    encoded_value = quote(raw_value, safe="")

    url = f"{BASE_URL}/cookies/set/{encoded_name}/{encoded_value}"

    response = session.get(url, timeout=TIMEOUT)

    # Assert that the response indicates success (any 2xx code is acceptable).
    assert is_success_status(response.status_code), (
        f"Expected a 2xx response, got {response.status_code}"
    )

    # The requirement is about percent‑decoding of the path segments,
    # which should result in a cookie whose name and value are the decoded
    # strings.  We verify this via the cookies returned by the server.
    #
    # NOTE: The exact representation of cookies (e.g., whether spaces are
    # allowed in cookie names) may vary between implementations.  This
    # assertion follows the requirement directly: the cookie name and value
    # must match the decoded strings.
    assert raw_name in response.cookies, (
        f"Expected cookie name '{raw_name}' to be set, but got cookies: "
        f"{list(response.cookies.keys())}"
    )
    assert response.cookies.get(raw_name) == raw_value, (
        f"Expected cookie '{raw_name}' to have value '{raw_value}', "
        f"but got '{response.cookies.get(raw_name)}'"
    )
