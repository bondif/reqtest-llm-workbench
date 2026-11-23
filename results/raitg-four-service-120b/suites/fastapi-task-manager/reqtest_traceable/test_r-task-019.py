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
    # (Assuming the OpenAPI spec documents 200 for this endpoint; if other 2xx are documented they would also be acceptable.)
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # Assert that the response Content-Type indicates JSON.
    # Uncertainty: The exact media type may include charset parameters; we only check for 'application/json' substring.
    content_type = response.headers.get("Content-Type", "")
    assert "application/json" in content_type.lower(), f"Unexpected Content-Type: {content_type}"

    # Parse the JSON body.
    try:
        spec = response.json()
    except json.JSONDecodeError as exc:
        pytest.fail(f"Response body is not valid JSON: {exc}")

    # Assert that the top‑level object contains an 'openapi' field indicating version 3.x.
    assert isinstance(spec, dict), "OpenAPI spec should be a JSON object"
    assert "openapi" in spec, "Missing 'openapi' field in specification"
    openapi_version = spec["openapi"]
    assert isinstance(openapi_version, str), "'openapi' field should be a string"
    assert re.match(r"^3\.\d+\.\d+$", openapi_version), f"'openapi' version does not appear to be 3.x: {openapi_version}"

    # Additional minimal OpenAPI required fields (info) are commonly present; we assert their existence
    # as a reasonable interpretation of "OpenAPI 3.x JSON specification".
    # Uncertainty: The requirement does not explicitly demand these fields.
    assert "info" in spec, "Missing 'info' object in OpenAPI specification"
    assert isinstance(spec["info"], dict), "'info' should be an object"
    assert "title" in spec["info"], "Missing 'title' in OpenAPI 'info' object"
    assert "version" in spec["info"], "Missing 'version' in OpenAPI 'info' object"
