import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def is_success(status_code: int) -> bool:
    """Return True for any 2xx HTTP status code."""
    return 200 <= status_code < 300


@pytest.mark.parametrize(
    "user,passwd,expected_success",
    [
        ("testuser", "testpass", True),   # both segments provided -> should route
        ("testuser", None, False),       # missing password segment
        (None, "testpass", False),       # missing user segment
    ],
)
def test_basic_auth_routing(user, passwd, expected_success):
    """
    Verify that the /basic-auth/<user>/<passwd> endpoint is reachable only when
    both <user> and <passwd> path segments are supplied.
    """
    # Build the URL according to which segments are present.
    if user is not None and passwd is not None:
        url = f"{BASE_URL}/basic-auth/{user}/{passwd}"
    elif user is not None:
        # Password segment omitted
        url = f"{BASE_URL}/basic-auth/{user}"
    else:
        # User segment omitted; keep the empty segment to preserve the path structure.
        # Some frameworks treat a double slash as an empty segment.
        url = f"{BASE_URL}/basic-auth//{passwd}"

    response = requests.get(url, timeout=TIMEOUT)

    if expected_success:
        # The specification does not list explicit success codes; accept any 2xx.
        assert is_success(response.status_code), (
            f"Expected a successful (2xx) response for URL {url}, "
            f"got {response.status_code}"
        )
    else:
        # When a required segment is missing, the service should not route to the
        # endpoint. The exact non‑success code is not documented, so we assert that
        # the response is not a 2xx code.
        assert not is_success(response.status_code), (
            f"Expected a non‑successful response for URL {url}, "
            f"got {response.status_code}"
        )
