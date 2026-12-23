import json
import urllib.parse

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_delete_endpoint_returns_expected_json():
    """
    Test that DELETE /delete returns a JSON response containing the expected keys
    and that the values correspond to the request data.
    """
    # Unique test data
    params = {"testparam": "123"}
    headers = {"X-Test-Header": "TestValue"}
    json_body = {"key": "value"}

    # Send DELETE request with query params, custom header, and JSON body
    response = requests.delete(
        f"{BASE_URL}/delete",
        params=params,
        headers=headers,
        json=json_body,
        timeout=20,
    )

    # Accept any 2xx success code
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # Parse JSON response
    try:
        resp_json = response.json()
    except json.JSONDecodeError as exc:
        pytest.fail(f"Response is not valid JSON: {exc}")

    # Expected keys in the response
    expected_keys = {"url", "args", "headers", "form", "data", "files", "json", "origin"}
    missing_keys = expected_keys - resp_json.keys()
    assert not missing_keys, f"Missing keys in response JSON: {missing_keys}"

    # Verify URL (may include query string)
    encoded_params = urllib.parse.urlencode(params)
    expected_url = f"{BASE_URL}/delete?{encoded_params}"
    # Some services may omit the query string in the URL field; accept either form
    assert (
        resp_json["url"] == expected_url or resp_json["url"].startswith(f"{BASE_URL}/delete")
    ), f"Unexpected URL: {resp_json['url']}"

    # Verify query parameters
    assert resp_json["args"] == params, f"Unexpected args: {resp_json['args']}"

    # Verify headers contain the custom header (case-sensitive)
    assert (
        resp_json["headers"].get("X-Test-Header") == "TestValue"
    ), f"Missing or incorrect custom header: {resp_json['headers']}"

    # Verify form data is empty (no form data was sent)
    assert resp_json["form"] == {}, f"Expected empty form data, got: {resp_json['form']}"

    # Verify raw data is empty (JSON body is sent via 'json' field)
    assert resp_json["data"] == "", f"Expected empty raw data, got: {resp_json['data']}"

    # Verify files is empty (no files were uploaded)
    assert resp_json["files"] == {}, f"Expected empty files, got: {resp_json['files']}"

    # Verify JSON body matches what was sent
    assert resp_json["json"] == json_body, f"Unexpected JSON body: {resp_json['json']}"

    # Verify origin is a string (exact value may vary depending on environment)
    assert isinstance(resp_json["origin"], str), f"Origin is not a string: {resp_json['origin']}"
