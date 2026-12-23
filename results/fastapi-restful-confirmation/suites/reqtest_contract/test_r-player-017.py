import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
OPENAPI_PATH = "/openapi.json"
TIMEOUT = 20  # seconds


def test_openapi_spec_served():
    """
    Verify that the service serves a valid OpenAPI 3.x JSON specification at GET /openapi.json.
    """
    url = f"{BASE_URL}{OPENAPI_PATH}"
    response = requests.get(url, timeout=TIMEOUT)

    # The endpoint must return HTTP 200
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    # The response should be JSON
    try:
        spec = response.json()
    except ValueError as exc:
        pytest.fail(f"Response is not valid JSON: {exc}")

    # The OpenAPI spec must contain the 'openapi' field indicating the version
    assert "openapi" in spec, "Missing 'openapi' field in specification"
    assert isinstance(spec["openapi"], str), "'openapi' field must be a string"
    assert spec["openapi"].startswith("3."), f"Expected OpenAPI 3.x, got {spec['openapi']}"

    # The spec should include a 'paths' object
    assert "paths" in spec, "Missing 'paths' field in specification"
    assert isinstance(spec["paths"], dict), "'paths' field must be a dictionary"
