import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.parametrize(
    "params",
    [
        # Test case: 'url' parameter is missing
        {},
        # Test case: 'url' parameter is malformed
        {"url": "htp://bad-url"},
    ],
)
def test_redirect_to_missing_or_malformed_url_returns_400(params):
    """
    The system shall respond with HTTP 400 when the 'url' parameter of /redirect-to is missing or malformed.
    """
    response = requests.get(f"{BASE_URL}/redirect-to", params=params, timeout=20)
    assert response.status_code == 400, (
        f"Expected status code 400 for params {params}, "
        f"but got {response.status_code} with body: {response.text}"
    )
