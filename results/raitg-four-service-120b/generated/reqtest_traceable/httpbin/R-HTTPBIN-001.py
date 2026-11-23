import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
ENDPOINT = "/get"
TIMEOUT = 20  # seconds


def test_get_endpoint_returns_expected_fields():
    """
    The system shall respond to GET /get with a JSON object containing the request's URL,
    headers, arguments, and origin IP.
    """
    # Unique test data
    params = {"test_param": "value123"}
    custom_header = {"X-Custom-Header": "HeaderValue"}

    # Perform the request
    response = requests.get(
        f"{BASE_URL}{ENDPOINT}",
        params=params,
        headers=custom_header,
        timeout=TIMEOUT,
    )

    # The OpenAPI spec does not document response codes, so we only assert that a response was received.
    # If the service returns a non-2xx code, the following assertions will likely fail, which is acceptable.

    # Ensure the response is JSON
    assert response.headers.get("Content-Type", "").startswith("application/json"), (
        "Response Content-Type is not JSON"
    )

    json_body = response.json()
    assert isinstance(json_body, dict), "Response JSON is not an object"

    # Assert presence of required top‑level keys
    for key in ("url", "headers", "args", "origin"):
        assert key in json_body, f"Missing expected key '{key}' in response JSON"

    # Verify the URL field (uncertainty: exact formatting of query string ordering)
    expected_url = f"{BASE_URL}{ENDPOINT}?test_param=value123"
    assert json_body["url"] == expected_url, (
        f"URL mismatch: expected '{expected_url}', got '{json_body['url']}'"
    )

    # Verify arguments
    assert isinstance(json_body["args"], dict), "args field is not a dict"
    assert json_body["args"] == params, (
        f"Arguments mismatch: expected {params}, got {json_body['args']}"
    )

    # Verify headers contain the custom header (case‑insensitive key handling)
    assert isinstance(json_body["headers"], dict), "headers field is not a dict"
    # Normalize header keys to lower case for comparison
    headers_normalized = {k.lower(): v for k, v in json_body["headers"].items()}
    assert "x-custom-header" in headers_normalized, "Custom header not reflected in response"
    assert headers_normalized["x-custom-header"] == "HeaderValue", (
        f"Custom header value mismatch: expected 'HeaderValue', got '{headers_normalized['x-custom-header']}'"
    )

    # Verify origin IP is a non‑empty string (exact value is uncertain)
    origin = json_body["origin"]
    assert isinstance(origin, str) and origin.strip(), "Origin IP is missing or empty"
