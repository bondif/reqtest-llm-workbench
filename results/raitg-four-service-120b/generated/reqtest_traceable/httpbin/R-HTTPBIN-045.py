import pytest
import requests
from http import HTTPStatus

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

# Test a selection of error status codes to verify the standard reason phrase appears in the response body.
@pytest.mark.parametrize(
    "code",
    [
        400,  # Bad Request
        404,  # Not Found
        500,  # Internal Server Error
        503,  # Service Unavailable
    ],
)
def test_status_endpoint_includes_reason_phrase(code):
    """
    The system shall include the standard reason phrase in the body when responding to
    /status/<code> with a code between 400 and 599.
    """
    url = f"{BASE_URL}/status/{code}"
    response = requests.get(url, timeout=TIMEOUT)

    # Verify the response status code matches the requested code.
    assert response.status_code == code, f"Expected status code {code}, got {response.status_code}"

    # Retrieve the standard reason phrase for the given HTTP status code.
    expected_phrase = HTTPStatus(code).phrase

    # Verify the response body contains the expected reason phrase.
    # Uncertainty: the body format (plain text, JSON, etc.) is not specified;
    # we simply check that the phrase appears somewhere in the raw text.
    assert expected_phrase in response.text, (
        f"Response body for status {code} does not contain expected phrase "
        f"'{expected_phrase}'. Body was: {response.text!r}"
    )
