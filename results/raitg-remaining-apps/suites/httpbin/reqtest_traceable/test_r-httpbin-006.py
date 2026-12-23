import pytest
import requests
from urllib.parse import urlparse, parse_qs

BASE_URL = "http://127.0.0.1:8000"

def test_put_put_endpoint():
    """
    Test that a PUT request to /put returns a JSON response containing the
    expected keys and values as specified by the requirement.
    """
    endpoint = f"{BASE_URL}/put"

    # Unique test data
    params = {"param1": "value1", "param2": "value2"}
    headers = {"X-Custom-Header": "CustomValue"}
    raw_data = "This is raw data for the PUT request."

    # Perform the PUT request with a finite timeout
    response = requests.put(
        endpoint,
        params=params,
        headers=headers,
        data=raw_data,
        timeout=20,
    )

    # The service should respond with a 2xx status code; 200 is the default for httpbin
    assert response.status_code == 200, f"Unexpected status code: {response.status_code}"

    # Parse the JSON response
    resp_json = response.json()

    # Traceability: each expected key must be present
    expected_keys = {"url", "args", "headers", "form", "data", "files", "json", "origin"}
    assert expected_keys.issubset(resp_json.keys()), f"Missing keys in response: {expected_keys - resp_json.keys()}"

    # Verify the URL field includes the request path and query parameters
    returned_url = resp_json["url"]
    parsed_returned = urlparse(returned_url)
    assert parsed_returned.path == "/put", f"Unexpected path in URL: {parsed_returned.path}"
    returned_query = parse_qs(parsed_returned.query)
    # parse_qs returns values as lists; convert to simple dict for comparison
    returned_query_simple = {k: v[0] for k, v in returned_query.items()}
    assert returned_query_simple == params, f"Query parameters mismatch: expected {params}, got {returned_query_simple}"

    # Verify the args field matches the query parameters
    assert resp_json["args"] == params, f"Args field mismatch: expected {params}, got {resp_json['args']}"

    # Verify headers include the custom header (case-insensitive)
    returned_headers = resp_json["headers"]
    # httpbin normalizes header names to title case
    header_key = "X-Custom-Header"
    assert header_key in returned_headers, f"Missing header {header_key} in response"
    assert returned_headers[header_key] == headers[header_key], (
        f"Header value mismatch for {header_key}: expected {headers[header_key]}, got {returned_headers[header_key]}"
    )

    # Verify form data is empty because we sent raw data, not form-encoded
    assert resp_json["form"] == {}, f"Expected empty form data, got {resp_json['form']}"

    # Verify raw data is returned in the 'data' field
    assert resp_json["data"] == raw_data, f"Data field mismatch: expected {raw_data}, got {resp_json['data']}"

    # Verify files field is empty (no file uploads were sent)
    assert resp_json["files"] == {}, f"Expected empty files, got {resp_json['files']}"

    # Verify json field is None because we did not send JSON payload
    assert resp_json["json"] is None, f"Expected json field to be None, got {resp_json['json']}"

    # Verify origin field is present and is a non-empty string
    origin = resp_json["origin"]
    assert isinstance(origin, str) and origin, "Origin field should be a non-empty string"
    # The exact value of origin may vary depending on the test environment; we only check its presence and type.
