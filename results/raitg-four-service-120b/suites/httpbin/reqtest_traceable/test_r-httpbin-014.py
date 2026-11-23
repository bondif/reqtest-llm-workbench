import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


@pytest.mark.parametrize(
    "code",
    [
        100,  # informational
        200,  # success
        301,  # redirection
        404,  # client error
        500,  # server error
        599,  # highest defined HTTP status code
    ],
)
def test_status_endpoint_returns_requested_code(code):
    """
    Verify that GET /status/<code> returns an HTTP response with the exact status code requested.
    """
    url = f"{BASE_URL}/status/{code}"
    response = requests.get(url, timeout=TIMEOUT)

    # The requirement explicitly states that the response must bear the requested status code.
    assert response.status_code == code, f"Expected status {code}, got {response.status_code}"

    # Uncertainty: The OpenAPI spec provided is empty, so no assertions about response body or headers.
