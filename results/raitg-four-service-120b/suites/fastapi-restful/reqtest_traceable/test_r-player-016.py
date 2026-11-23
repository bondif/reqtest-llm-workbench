import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_health_endpoint():
    """The system shall respond to GET /health/ with HTTP 200 and a status:'ok' JSON body."""
    url = f"{BASE_URL}/health/"
    response = requests.get(url, timeout=20)

    # Assert the HTTP status code is 200 as required.
    assert response.status_code == 200, f"Expected status code 200, got {response.status_code}"

    # Assert the response body is valid JSON.
    try:
        payload = response.json()
    except ValueError:
        pytest.fail("Response body is not valid JSON")

    # Assert the JSON payload is an object (dict).
    assert isinstance(payload, dict), "Response JSON should be an object"

    # Assert the JSON contains the required field with the correct value.
    assert payload.get("status") == "ok", f"Expected JSON field 'status' to be 'ok', got {payload.get('status')}"
