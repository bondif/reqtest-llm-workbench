import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.parametrize("count", [0, -1])
def test_redirect_count_invalid_returns_400(count):
    # NOTE: The exact endpoint and payload structure are not defined in the provided OpenAPI spec.
    # This test assumes an endpoint at /redirect that accepts a JSON body with a "redirect_count" field.
    # Adjust the URL and request format to match the actual service implementation.
    url = f"{BASE_URL}/redirect"
    payload = {"redirect_count": count}
    response = requests.post(url, json=payload, timeout=20)
    assert response.status_code == 400, f"Expected HTTP 400 for redirect_count={count}, got {response.status_code}"
