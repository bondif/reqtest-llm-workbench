import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_get_endpoint_returns_expected_json():
    """
    Test that GET /get returns a JSON object containing the request's URL,
    headers, arguments, and origin IP as specified by the requirement.
    """
    # Unique test data
    params = {"foo": "bar"}
    headers = {"X-Test-Header": "testvalue"}

    # Perform the request with a finite timeout
    response = requests.get(
        f"{BASE_URL}/get",
        params=params,
        headers=headers,
        timeout=20,
    )

    # Assert that the response status code indicates success (any 2xx)
    assert 200 <= response.status_code < 300, (
        f"Expected 2xx status code, got {response.status_code}"
    )

    # Parse JSON response
    try:
        data = response.json()
    except ValueError as exc:
        pytest.fail(f"Response is not valid JSON: {exc}")

    # Assert that the JSON object contains the required keys
    required_keys = {"url", "headers", "args", "origin"}
    missing_keys = required_keys - data.keys()
    assert not missing_keys, f"Missing keys in response JSON: {missing_keys}"

    # Assert that 'url' field is a string and contains the request path and query
    url = data["url"]
    assert isinstance(url, str), f"'url' is not a string: {url}"
    assert "/get" in url, f"'url' does not contain '/get': {url}"
    # The query string may be encoded; check that the parameter appears
    assert "foo=bar" in url, f"'url' does not contain query 'foo=bar': {url}"

    # Assert that 'args' field contains the query parameters we sent
    args = data["args"]
    assert isinstance(args, dict), f"'args' is not a dict: {args}"
    assert args.get("foo") == "bar", f"Expected args['foo'] == 'bar', got {args.get('foo')}"

    # Assert that 'headers' field contains the headers we sent
    resp_headers = data["headers"]
    assert isinstance(resp_headers, dict), f"'headers' is not a dict: {resp_headers}"
    # Header names may be case-insensitive; normalize to lower case for comparison
    header_key = "x-test-header"
    found = any(k.lower() == header_key for k in resp_headers)
    assert found, f"Header '{header_key}' not found in response headers: {resp_headers}"
    # Verify the header value
    for k, v in resp_headers.items():
        if k.lower() == header_key:
            assert v == "testvalue", f"Expected header '{header_key}' value 'testvalue', got '{v}'"

    # Assert that 'origin' field is a non-empty string (IP address)
    origin = data["origin"]
    assert isinstance(origin, str), f"'origin' is not a string: {origin}"
    assert origin, f"'origin' is empty"

    # Note: The exact format of 'origin' may vary (e.g., IPv4 or IPv6). The test only
    # verifies that it is a non-empty string, as required by the specification.
