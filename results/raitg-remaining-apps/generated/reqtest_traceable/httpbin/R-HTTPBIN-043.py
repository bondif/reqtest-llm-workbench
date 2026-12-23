import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
ECHO_ENDPOINT = "/echo"

# Unique test data to avoid accidental caching or collisions
TEST_MESSAGE = "unique-test-message-987654321"

def _assert_content_length_matches_body(response: requests.Response) -> None:
    """
    Assert that the response includes a Content-Length header and that its value
    equals the byte length of the response body.
    """
    # The requirement specifies that the header must be present
    assert "Content-Length" in response.headers, (
        "Content-Length header is missing from the response"
    )
    # Convert header value to integer for comparison
    header_length = int(response.headers["Content-Length"])
    # The body length in bytes
    body_length = len(response.content)
    assert header_length == body_length, (
        f"Content-Length header value ({header_length}) does not match "
        f"actual body length ({body_length})"
    )

def test_echo_get_content_length():
    """
    Test that a GET request to the echo endpoint returns a response with a
    Content-Length header equal to the body byte length.
    """
    url = f"{BASE_URL}{ECHO_ENDPOINT}"
    params = {"message": TEST_MESSAGE}
    response = requests.get(url, params=params, timeout=20)

    # The requirement only specifies the presence of the header; any 2xx status
    # is acceptable for a successful echo operation.
    assert response.ok, f"GET request failed with status code {response.status_code}"
    _assert_content_length_matches_body(response)

def test_echo_post_content_length():
    """
    Test that a POST request to the echo endpoint returns a response with a
    Content-Length header equal to the body byte length.
    """
    url = f"{BASE_URL}{ECHO_ENDPOINT}"
    json_payload = {"message": TEST_MESSAGE}
    response = requests.post(url, json=json_payload, timeout=20)

    assert response.ok, f"POST request failed with status code {response.status_code}"
    _assert_content_length_matches_body(response)

# Note: The tests assume that the echo endpoint returns the raw message string
# as the response body. If the implementation returns a JSON object instead,
# the body length will still be measured in bytes, so the test will still
# validate the requirement. However, if the service wraps the message in
# additional JSON structure, the body length will differ from the raw
# message length, which is acceptable as the requirement only concerns the
# header value matching the actual body length.
