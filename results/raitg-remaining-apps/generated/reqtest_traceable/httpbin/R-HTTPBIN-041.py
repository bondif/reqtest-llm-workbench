import base64
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

# The following endpoint path is assumed based on the requirement description.
# It may need to be adjusted to match the actual service implementation.
ENDPOINT_TEMPLATE = "/auth/{user}/{passwd}"


def _make_request(user: str, passwd: str, auth_user: str, auth_passwd: str) -> requests.Response:
    """
    Helper to send a GET request to the authentication endpoint with Basic Auth.
    """
    url = BASE_URL + ENDPOINT_TEMPLATE.format(user=user, passwd=passwd)
    credentials = f"{auth_user}:{auth_passwd}".encode("utf-8")
    auth_header = "Basic " + base64.b64encode(credentials).decode("ascii")
    headers = {"Authorization": auth_header}
    return requests.get(url, headers=headers, timeout=20)


def test_url_decoding_success_with_encoded_path_segments():
    """
    The system should URL-decode the <user> and <passwd> path segments before comparing
    against the supplied Basic credentials. This test verifies that when the path segments
    are URL-encoded and the Basic Auth header contains the decoded credentials,
    the request succeeds (HTTP 200).
    """
    # Test data with special characters that require URL encoding
    raw_user = "user+name"
    raw_passwd = "p@ss/w?rd"

    # URL-encoded path segments
    encoded_user = "user%2Bname"
    encoded_passwd = "p%40ss%2Fw%3Frd"

    # Basic Auth header uses decoded credentials
    response = _make_request(encoded_user, encoded_passwd, raw_user, raw_passwd)

    # Expect a successful response (any documented 2xx code; here we assume 200)
    assert response.status_code == 200, f"Expected 200 OK, got {response.status_code}"


def test_url_decoding_failure_with_encoded_credentials():
    """
    If the system does not URL-decode the path segments, it would incorrectly compare
    the encoded path segments against the Basic credentials. This test ensures that
    providing Basic credentials that match the encoded values (rather than the decoded
    values) results in a failure (non-200 status code).
    """
    raw_user = "user+name"
    raw_passwd = "p@ss/w?rd"

    encoded_user = "user%2Bname"
    encoded_passwd = "p%40ss%2Fw%3Frd"

    # Basic Auth header uses encoded credentials (incorrect for the intended comparison)
    response = _make_request(encoded_user, encoded_passwd, encoded_user, encoded_passwd)

    # Expect a failure response (e.g., 401 Unauthorized)
    assert response.status_code != 200, f"Expected non-200 status, got {response.status_code}"


def test_url_decoding_success_with_unencoded_path_segments():
    """
    This test verifies that the system also accepts unencoded path segments when the
    Basic credentials match the path segments. It confirms that decoding is not
    required for plain text segments, but the system still behaves correctly.
    """
    raw_user = "user+name"
    raw_passwd = "p@ss/w?rd"

    # Unencoded path segments
    user = raw_user
    passwd = raw_passwd

    response = _make_request(user, passwd, raw_user, raw_passwd)

    assert response.status_code == 200, f"Expected 200 OK, got {response.status_code}"
