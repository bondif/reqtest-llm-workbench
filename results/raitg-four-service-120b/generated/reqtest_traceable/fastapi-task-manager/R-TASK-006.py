import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_skip_negative_returns_422():
    """
    The requirement states that a negative `skip` parameter must result in HTTP 422.
    The exact endpoint that accepts `skip` is not documented in the provided OpenAPI
    specification, so this test uses the base URL as a reasonable fallback. If the
    service expects `skip` on a different path, adjust `url` accordingly.
    """
    url = BASE_URL  # Uncertainty: endpoint path not specified in the spec
    params = {"skip": -1}
    response = requests.get(url, params=params, timeout=20)
    assert response.status_code == 422, (
        f"Expected HTTP 422 for negative skip, got {response.status_code}"
    )
