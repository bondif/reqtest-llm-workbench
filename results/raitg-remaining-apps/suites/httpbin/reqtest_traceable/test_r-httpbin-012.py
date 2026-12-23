import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_get_headers_mirrors_request_headers():
    endpoint = "/headers"
    url = BASE_URL + endpoint

    # Unique test headers
    test_headers = {
        "X-My-Test-Header-1": "test-value-1",
        "X-My-Test-Header-2": "test-value-2",
    }

    # Send GET request with custom headers
    response = requests.get(url, headers=test_headers, timeout=20)

    # Assert status code is 2xx
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # Assert content type is application/json
    content_type = response.headers.get("Content-Type", "")
    assert content_type.startswith("application/json"), f"Unexpected Content-Type: {content_type}"

    # Parse JSON
    try:
        json_data = response.json()
    except ValueError as e:
        pytest.fail(f"Response is not valid JSON: {e}")

    # Assert 'headers' field exists
    assert "headers" in json_data, "'headers' field missing in response JSON"

    headers_field = json_data["headers"]
    # Assert 'headers' field is a dict
    assert isinstance(headers_field, dict), f"'headers' field is not a dict: {type(headers_field)}"

    # Assert headers_field is not empty
    assert headers_field, "'headers' field is empty"

    # For each test header, assert it is present and value matches
    for key, expected_value in test_headers.items():
        # Header names are case-insensitive in HTTP, but JSON keys are case-sensitive.
        # We assume the service mirrors header names exactly.
        assert key in headers_field, f"Header '{key}' missing in response"
        actual_value = headers_field[key]
        assert actual_value == expected_value, f"Header '{key}' value mismatch: expected '{expected_value}', got '{actual_value}'"

    # The service may add additional headers; we don't assert on them.

    # Record uncertainty: we don't know if the service includes standard headers like 'Host' or 'User-Agent'.
    # Those are not required by the specification and are not asserted.
