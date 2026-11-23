import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def _assert_success_status(response: requests.Response):
    """Assert that the response has a successful 2xx status code."""
    assert response.status_code // 100 == 2, f"Unexpected status code {response.status_code}"


def _assert_required_keys(json_body: dict):
    """Assert that all keys required by the specification are present."""
    required_keys = ["url", "args", "headers", "form", "data", "files", "json", "origin"]
    for key in required_keys:
        assert key in json_body, f"Missing key '{key}' in response"


def test_post_with_json_and_query_params():
    """
    Verify that a POST with JSON payload and query parameters returns the expected
    structure and that the JSON and args are reflected correctly.
    """
    url = f"{BASE_URL}/post"
    params = {"arg1": "val1", "arg2": "val2"}
    headers = {"X-Test-Header": "TestValue"}
    json_payload = {"key": "value", "number": 42}

    resp = requests.post(
        url,
        params=params,
        headers=headers,
        json=json_payload,
        timeout=20,
    )
    _assert_success_status(resp)

    data = resp.json()
    _assert_required_keys(data)

    # args should contain the query parameters we sent
    assert data["args"].get("arg1") == "val1"
    assert data["args"].get("arg2") == "val2"

    # json should echo the payload we sent
    assert data["json"] == json_payload

    # The custom header should be present (header name case may vary)
    # Uncertainty: exact case of header names in the response; we search case‑insensitively.
    header_key = next((k for k in data["headers"] if k.lower() == "x-test-header"), None)
    assert header_key is not None, "Custom header 'X-Test-Header' not found in response headers"
    assert data["headers"][header_key] == "TestValue"


def test_post_with_form_and_file():
    """
    Verify that a POST with form fields and a file returns the expected structure
    and that the form and files sections reflect the submitted data.
    """
    url = f"{BASE_URL}/post"
    form_data = {"field1": "value1", "field2": "value2"}
    files = {"file": ("test.txt", b"Hello World", "text/plain")}

    resp = requests.post(
        url,
        data=form_data,
        files=files,
        timeout=20,
    )
    _assert_success_status(resp)

    data = resp.json()
    _assert_required_keys(data)

    # form should contain the submitted fields
    assert data["form"] == form_data

    # files should contain the uploaded file; representation may vary.
    # Uncertainty: some services return file content as a string, others as metadata.
    assert "file" in data["files"], "Uploaded file not present in response 'files' section"
    # If the service returns the file content, it should include the original bytes.
    if isinstance(data["files"]["file"], str):
        assert "Hello World" in data["files"]["file"]
    else:
        # If the service returns a dict, check that the filename matches.
        assert data["files"]["file"].get("filename") == "test.txt"


def test_post_returns_all_required_keys_even_when_empty():
    """
    Ensure that the response always includes the required top‑level keys,
    even when no payload is sent.
    """
    url = f"{BASE_URL}/post"
    resp = requests.post(url, timeout=20)
    _assert_success_status(resp)

    data = resp.json()
    _assert_required_keys(data)

    # When nothing is sent, these sections should be empty structures.
    assert data["args"] == {}
    assert data["form"] == {}
    assert data["files"] == {}
    assert data["json"] is None or data["json"] == {}
    # 'data' may be an empty string or null depending on implementation.
    # We accept either.
    assert data["data"] in ("", None)  # type: ignore[arg-type]
