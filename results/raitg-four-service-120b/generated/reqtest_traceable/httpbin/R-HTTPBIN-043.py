import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

@pytest.fixture(scope="session")
def echo_url():
    """
    The OpenAPI spec does not document the echo endpoint, but the requirement
    explicitly refers to "echo endpoints".  We assume a conventional path
    `/echo` that mirrors the request body in the response.
    """
    return f"{BASE_URL}/echo"

def test_echo_endpoint_content_length(echo_url):
    # Unique test payload
    payload = {"message": "unique_test_payload_42"}

    # Perform the request with a finite timeout
    response = requests.post(echo_url, json=payload, timeout=TIMEOUT)

    # Assert that the response is a documented successful 2xx code.
    # Since the spec is empty, we accept any 2xx status as success.
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # The requirement: response must include a Content-Length header equal to the body byte length.
    assert "Content-Length" in response.headers, "Missing Content-Length header in response"

    # Compute expected length: length of the raw response body in bytes.
    expected_length = len(response.content)
    try:
        reported_length = int(response.headers["Content-Length"])
    except ValueError:
        pytest.fail(f"Content-Length header is not an integer: {response.headers['Content-Length']}")

    assert reported_length == expected_length, (
        f"Content-Length header ({reported_length}) does not match actual body length ({expected_length})"
    )
