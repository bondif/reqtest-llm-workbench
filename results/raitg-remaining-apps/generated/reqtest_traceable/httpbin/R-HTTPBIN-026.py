import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.parametrize(
    "status_code",
    [
        200,  # below 300
        400,  # above 399
        299,  # just below 300
        500,  # far above 399
    ],
)
def test_redirect_to_status_code_outside_300_399_returns_400(status_code):
    """
    The system shall respond with HTTP 400 when /redirect-to receives a status_code
    outside the 300-399 range.
    """
    url = f"{BASE_URL}/redirect-to"
    params = {"status_code": status_code}
    response = requests.get(url, params=params, timeout=20)
    assert (
        response.status_code == 400
    ), f"Expected 400 for status_code={status_code}, got {response.status_code}"
