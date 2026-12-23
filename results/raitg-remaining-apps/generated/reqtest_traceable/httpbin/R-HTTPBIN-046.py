import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.parametrize(
    "code",
    [
        200,  # OK
        201,  # Created
        204,  # No Content
        400,  # Bad Request
        404,  # Not Found
        500,  # Internal Server Error
    ],
)
def test_status_endpoint_returns_requested_code(code):
    """
    The system shall accept POST requests on /status/<code> and return the requested code.
    """
    url = f"{BASE_URL}/status/{code}"
    response = requests.post(url, timeout=20)
    assert (
        response.status_code == code
    ), f"Expected status code {code} but got {response.status_code}"
