import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
ENDPOINT = "/redirect-to"
TIMEOUT = 20  # seconds


def build_url(status_code: int) -> str:
    """
    Construct the full URL for the /redirect-to endpoint with the given status_code query parameter.
    """
    return f"{BASE_URL}{ENDPOINT}?status_code={status_code}"


@pytest.mark.parametrize(
    "invalid_status_code",
    [
        200,   # below 300 range
        250,   # below 300 range
        400,   # above 399 range
        500,   # above 399 range
        0,     # clearly invalid
        -1,    # negative value
        999,   # far outside range
    ],
)
def test_redirect_to_invalid_status_code_returns_400(invalid_status_code):
    """
    The system shall respond with HTTP 400 when /redirect-to receives a status_code outside the 300-399 range.
    """
    url = build_url(invalid_status_code)
    response = requests.get(url, timeout=TIMEOUT)
    assert response.status_code == 400, f"Expected 400 for status_code={invalid_status_code}, got {response.status_code}"


@pytest.mark.parametrize(
    "valid_status_code",
    [
        300,
        301,
        302,
        303,
        307,
        308,
    ],
)
def test_redirect_to_valid_status_code_not_400(valid_status_code):
    """
    For status_code values within the 300-399 range the service must NOT return 400.
    The exact success code is not mandated by the requirement, so we only assert it is not 400.
    """
    url = build_url(valid_status_code)
    response = requests.get(url, timeout=TIMEOUT)
    # The requirement does not specify which 2xx/3xx code should be returned,
    # only that 400 must not be returned for valid codes.
    assert response.status_code != 400, f"Did not expect 400 for status_code={valid_status_code}, got {response.status_code}"
