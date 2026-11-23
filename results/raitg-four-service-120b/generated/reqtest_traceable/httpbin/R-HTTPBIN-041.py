import base64
import urllib.parse

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _basic_auth_header(username: str, password: str) -> dict:
    """Create a dict with the Authorization header for HTTP Basic auth."""
    token = base64.b64encode(f"{username}:{password}".encode()).decode()
    return {"Authorization": f"Basic {token}"}


@pytest.fixture(scope="module")
def decoded_credentials():
    """
    Provide a pair of credentials that contain characters requiring URL‑encoding.
    """
    user = "user@example.com"      # contains '@' which must be %40 when encoded
    passwd = "p@ss word"           # contains '@' and a space which must be %40 and %20
    return user, passwd


def test_url_decode_before_basic_auth_success(decoded_credentials):
    """
    The service must URL‑decode the <user> and <passwd> path segments before
    comparing them to the supplied Basic Authentication credentials.

    This test constructs a request where the path contains URL‑encoded values
    that, once decoded, match the credentials supplied via the Authorization header.
    A successful (2xx) response indicates that the server performed the required
    decoding before comparison.
    """
    user, passwd = decoded_credentials

    # Encode the path segments as they would appear in a URL.
    encoded_user = urllib.parse.quote(user, safe="")
    encoded_passwd = urllib.parse.quote(passwd, safe="")

    # NOTE: The exact endpoint path is not documented in the provided OpenAPI spec.
    # We assume the service exposes a path of the form /login/{user}/{passwd}.
    # Adjust the path as needed to match the actual implementation.
    url = f"{BASE_URL}/login/{encoded_user}/{encoded_passwd}"

    headers = _basic_auth_header(user, passwd)

    response = requests.get(url, headers=headers, timeout=TIMEOUT)

    # Accept any documented successful 2xx response.
    assert 200 <= response.status_code < 300, (
        f"Expected a successful 2xx response, got {response.status_code}"
    )


def test_url_decode_before_basic_auth_failure(decoded_credentials):
    """
    Verify that when the supplied Basic credentials do NOT match the decoded
    path segments, the service rejects the request (e.g., with 401 Unauthorized
    or any non‑2xx status). This ensures the comparison is actually performed
    after decoding rather than being bypassed.
    """
    user, passwd = decoded_credentials

    encoded_user = urllib.parse.quote(user, safe="")
    encoded_passwd = urllib.parse.quote(passwd, safe="")

    url = f"{BASE_URL}/login/{encoded_user}/{encoded_passwd}"

    # Supply mismatching credentials.
    wrong_user = "wrong_user"
    wrong_passwd = "wrong_pass"
    headers = _basic_auth_header(wrong_user, wrong_passwd)

    response = requests.get(url, headers=headers, timeout=TIMEOUT)

    # The service should not return a successful 2xx status for mismatched credentials.
    assert not (200 <= response.status_code < 300), (
        f"Expected authentication failure, but got {response.status_code}"
    )
