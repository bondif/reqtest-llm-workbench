import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_options_cors_headers():
    """
    The system shall respond to OPTIONS requests with appropriate
    Access-Control-Allow-Methods and Access-Control-Allow-Headers.
    """
    url = f"{BASE_URL}/"
    response = requests.options(url, timeout=20)

    # The specification does not document which exact 2xx code is used,
    # so any successful 2xx response is acceptable.
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # The requirement mandates the presence of these CORS headers.
    # Their exact values are not documented, so we only assert that they exist
    # and contain a non‑empty string.
    assert "Access-Control-Allow-Methods" in response.headers, "Missing Access-Control-Allow-Methods header"
    methods = response.headers.get("Access-Control-Allow-Methods", "")
    assert isinstance(methods, str) and methods.strip(), "Access-Control-Allow-Methods header is empty"

    assert "Access-Control-Allow-Headers" in response.headers, "Missing Access-Control-Allow-Headers header"
    headers = response.headers.get("Access-Control-Allow-Headers", "")
    assert isinstance(headers, str) and headers.strip(), "Access-Control-Allow-Headers header is empty"

    # Note: The specific allowed methods/headers are not defined in the OpenAPI spec,
    # so we do not assert particular values here. If the service returns empty
    # or missing headers, the test will fail as required.
