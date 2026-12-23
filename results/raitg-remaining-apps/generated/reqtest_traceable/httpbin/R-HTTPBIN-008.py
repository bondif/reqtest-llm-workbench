import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_patch_response_contains_expected_fields():
    """
    Test that a PATCH request to /patch returns a JSON response containing the
    required keys and that the values match the request data.
    """
    url = f"{BASE_URL}/patch"
    params = {"foo": "bar", "baz": "qux"}
    headers = {"X-Test-Header": "TestValue"}
    data = "raw data string"
    files = {"file": ("test.txt", b"file content", "text/plain")}

    response = requests.patch(
        url,
        params=params,
        headers=headers,
        data=data,
        files=files,
        timeout=20,
    )

    # Accept any 2xx status code
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    json_resp = response.json()

    # Expected keys in the response
    expected_keys = {"url", "args", "headers", "form", "data", "files", "json", "origin"}
    missing_keys = expected_keys - json_resp.keys()
    assert not missing_keys, f"Missing keys in response: {missing_keys}"

    # URL should contain the base URL and the /patch path with query parameters
    assert json_resp["url"].startswith(f"{BASE_URL}/patch"), f"URL mismatch: {json_resp['url']}"
    # The query string may be reordered; check that both parameters are present
    assert "foo=bar" in json_resp["url"] and "baz=qux" in json_resp["url"], f"Query params missing in URL: {json_resp['url']}"

    # Args should reflect the query parameters
    assert json_resp["args"].get("foo") == ["bar"], f"Args 'foo' mismatch: {json_resp['args'].get('foo')}"
    assert json_resp["args"].get("baz") == ["qux"], f"Args 'baz' mismatch: {json_resp['args'].get('baz')}"

    # Headers should include the custom header we sent
    # Note: The service may add additional headers; we only check the one we set
    assert json_resp["headers"].get("X-Test-Header") == "TestValue", (
        f"Header 'X-Test-Header' mismatch: {json_resp['headers'].get('X-Test-Header')}"
    )

    # Form data should be empty because we sent raw data, not form-encoded data
    assert json_resp["form"] == {}, f"Form should be empty: {json_resp['form']}"

    # Data should contain the raw data string we sent
    assert json_resp["data"] == data, f"Data mismatch: {json_resp['data']}"

    # Files should contain the uploaded file content
    # Note: The exact structure of the 'files' field may vary; we assume it returns the file content as a string.
    assert "file" in json_resp["files"], f"File key missing in response: {json_resp['files']}"
    assert json_resp["files"]["file"] == "file content", f"File content mismatch: {json_resp['files']['file']}"

    # JSON body should be empty because we did not send a JSON payload
    # Note: Some services may return null or an empty object; we accept both.
    assert json_resp["json"] == {} or json_resp["json"] is None, f"JSON should be empty: {json_resp['json']}"

    # Origin should be a non-empty string (typically the client's IP)
    assert isinstance(json_resp["origin"], str) and json_resp["origin"], f"Origin missing or empty: {json_resp['origin']}"
