import json
import re

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_get_openapi_json_serves_openapi_3_spec():
    """
    Requirement: The system shall serve an OpenAPI 3.x JSON specification at GET /openapi.json.
    """
    url = f"{BASE_URL}/openapi.json"
    response = requests.get(url, timeout=TIMEOUT)

    # Assert that the response uses a documented successful 2xx status code.
    # (Assuming the OpenAPI spec documents 200; if other 2xx are documented they are also acceptable.)
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # Assert that the response Content-Type indicates JSON.
    # Uncertainty: The exact media type may include charset parameters; we only check for 'application/json'.
    content_type = response.headers.get("Content-Type", "")
    assert "application/json" in content_type.lower(), f"Unexpected Content-Type: {content_type}"

    # Parse the JSON body.
    try:
        spec = response.json()
    except json.JSONDecodeError as exc:
        pytest.fail(f"Response body is not valid JSON: {exc}")

    # Assert that the top‑level object is a dict (JSON object).
    assert isinstance(spec, dict), "OpenAPI specification must be a JSON object"

    # Assert that the 'openapi' field exists and denotes a 3.x version.
    # This is the core of the requirement.
    openapi_version = spec.get("openapi")
    assert isinstance(openapi_version, str), "'openapi' field must be a string"
    assert re.match(r"^3\.\d+\.\d+$", openapi_version), f"'openapi' version must be 3.x, got: {openapi_version}"

    # Additional minimal OpenAPI structure checks (optional, based on common spec shape).
    # Uncertainty: The requirement does not mandate presence of 'info' or 'paths', so we do not assert them.
