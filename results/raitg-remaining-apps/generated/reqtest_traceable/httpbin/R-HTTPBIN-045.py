import pytest
import requests
from http import HTTPStatus

BASE_URL = "http://127.0.0.1:8000"

# Test that the body of a /status/<code> response includes the standard reason phrase
# for all status codes in the 400–599 range.
@pytest.mark.parametrize(
    "code",
    [
        400,  # Bad Request
        404,  # Not Found
        418,  # I'm a teapot
        500,  # Internal Server Error
        503,  # Service Unavailable
    ],
)
def test_status_code_includes_reason_phrase(code: int) -> None:
    """
    Verify that the service returns the correct status code and that the response body
    contains the standard reason phrase for that code.
    """
    url = f"{BASE_URL}/status/{code}"
    response = requests.get(url, timeout=20)

    # Assert that the HTTP status code matches the requested code
    assert (
        response.status_code == code
    ), f"Expected status code {code}, got {response.status_code}"

    # Retrieve the standard reason phrase for the status code
    reason_phrase = HTTPStatus(code).phrase

    # Assert that the reason phrase is included somewhere in the response body
    assert (
        reason_phrase in response.text
    ), f"Expected reason phrase '{reason_phrase}' in response body, got: {response.text}"
