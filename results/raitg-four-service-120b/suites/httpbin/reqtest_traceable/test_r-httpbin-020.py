import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


@pytest.mark.parametrize(
    "user,passwd",
    [
        ("testuser", "testpass"),
        ("alice", "wonderland"),
        ("bob", "builder123"),
    ],
)
def test_basic_auth_missing_authorization_header_returns_401(user, passwd):
    """
    Verify that the endpoint /basic-auth/<user>/<passwd> returns HTTP 401
    when the Authorization header is completely omitted.
    """
    url = f"{BASE_URL}/basic-auth/{user}/{passwd}"
    # No Authorization header is sent deliberately.
    response = requests.get(url, timeout=TIMEOUT)

    # The requirement explicitly states a 401 response for missing auth.
    assert response.status_code == 401, (
        f"Expected status code 401 for missing Authorization header, "
        f"got {response.status_code} instead."
    )

    # Uncertainty: the specification does not define response body content,
    # so we do not assert on it.  Any body is acceptable.
