import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds
HEADERS = {"Accept": "application/json"}

def test_accept_header_returns_json():
    """
    Verify that when the client sends an Accept: application/json header,
    the service responds with a JSON payload (Content‑Type includes
    'application/json' and the body is JSON‑parseable).
    """
    # The OpenAPI spec does not define a specific endpoint for this check,
    # so we use the service root as a generic target.
    response = requests.get(BASE_URL, headers=HEADERS, timeout=TIMEOUT)

    # Assert that the response declares a JSON media type.
    content_type = response.headers.get("Content-Type", "")
    assert "application/json" in content_type.lower(), (
        f"Expected 'application/json' in Content-Type header, got '{content_type}'"
    )

    # Assert that the body can be parsed as JSON.
    try:
        payload = response.json()
    except ValueError as e:
        pytest.fail(f"Response body is not valid JSON: {e}")

    # Basic sanity check: the parsed JSON should be a dict or list.
    assert isinstance(payload, (dict, list)), (
        f"Parsed JSON payload is not a dict or list: {type(payload)}"
    )
