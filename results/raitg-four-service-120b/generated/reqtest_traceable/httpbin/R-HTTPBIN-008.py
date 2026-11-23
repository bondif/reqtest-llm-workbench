import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_patch_endpoint():
    """
    Verify that PATCH /patch returns a JSON body containing the required keys:
    url, args, headers, form, data, files, json, origin.
    """
    endpoint = f"{BASE_URL}/patch"

    # Unique test data
    json_payload = {"test_key": "test_value"}
    custom_headers = {"X-Custom-Header": "custom-value"}

    response = requests.patch(
        endpoint,
        json=json_payload,
        headers=custom_headers,
        timeout=TIMEOUT,
    )

    # Accept any successful 2xx status code (spec does not dictate a particular one)
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # Ensure response is JSON
    try:
        resp_json = response.json()
    except ValueError as e:
        pytest.fail(f"Response is not valid JSON: {e}")

    # Required top‑level keys
    required_keys = {"url", "args", "headers", "form", "data", "files", "json", "origin"}
    missing_keys = required_keys - resp_json.keys()
    assert not missing_keys, f"Response JSON missing keys: {missing_keys}"

    # Validate that the echoed JSON matches what we sent
    assert resp_json["json"] == json_payload, "Returned JSON does not match request payload"

    # Validate that the custom header is present (case‑insensitive header names)
    # Uncertainty: some services may normalize header names; we compare lower‑cased keys.
    returned_headers = {k.lower(): v for k, v in resp_json["headers"].items()}
    assert "x-custom-header" in returned_headers, "Custom header not echoed back"
    assert returned_headers["x-custom-header"] == "custom-value", "Custom header value mismatch"

    # Validate that query args are empty (none were sent)
    # Uncertainty: service might include default args; we only assert emptiness if present.
    assert resp_json["args"] == {} or resp_json["args"] == [], "Expected empty args"

    # Form, data, and files should be empty structures when only JSON is sent
    # Uncertainty: representation may differ (empty dict vs empty string); we accept both.
    assert resp_json["form"] in ({}, []), "Expected empty form"
    assert resp_json["data"] in ({}, []), "Expected empty data"
    assert resp_json["files"] in ({}, []), "Expected empty files"

    # The 'url' field should end with the endpoint path
    assert resp_json["url"].endswith("/patch"), f"URL field does not end with '/patch': {resp_json['url']}"
