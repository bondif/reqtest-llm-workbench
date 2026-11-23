import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_delete_endpoint_returns_expected_fields():
    """
    The system shall respond to DELETE /delete with JSON including
    url, args, headers, form, data, files, json and origin.
    """
    url = f"{BASE_URL}/delete"

    # Unique test data – using query parameters, a custom header, and a JSON body.
    params = {"test_param": "value123"}
    headers = {"X-Custom-Header": "HeaderValue"}
    json_body = {"key": "value"}

    response = requests.delete(
        url,
        params=params,
        headers=headers,
        json=json_body,
        timeout=20,  # Prevent hanging tests
    )

    # Accept any documented successful 2xx response code.
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # The response must be JSON and contain the required top‑level fields.
    data = response.json()
    required_fields = ["url", "args", "headers", "form", "data", "files", "json", "origin"]
    for field in required_fields:
        assert field in data, f"Missing required field '{field}' in response JSON"
