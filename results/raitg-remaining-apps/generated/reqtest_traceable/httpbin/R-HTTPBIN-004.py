import uuid
import requests
import pytest
import urllib.parse

BASE_URL = "http://127.0.0.1:8000"

EXPECTED_KEYS = {"url", "args", "headers", "form", "data", "files", "json", "origin"}

def test_post_post_endpoint():
    # Unique test data
    unique_id = str(uuid.uuid4())
    test_form = {"form_field": f"form_value_{unique_id}"}
    test_json = {"json_key": f"json_value_{unique_id}"}
    test_query_args = {"foo": f"bar_{unique_id}"}
    test_header = {"X-Test-Header": f"TestValue_{unique_id}"}
    test_file_name = "test.txt"
    test_file_content = f"file content {unique_id}"
    file_tuple = (test_file_name, test_file_content)

    # First request: form data, file upload, query args, custom header
    response1 = requests.post(
        f"{BASE_URL}/post",
        params=test_query_args,
        headers=test_header,
        data=test_form,
        files={"file": file_tuple},
        timeout=20,
    )
    assert 200 <= response1.status_code < 300, f"Unexpected status code: {response1.status_code}"
    json1 = response1.json()
    assert set(json1.keys()) == EXPECTED_KEYS, f"Unexpected keys: {set(json1.keys())}"

    # url should start with base URL and include query string
    assert json1["url"].startswith(f"{BASE_URL}/post"), f"Unexpected URL: {json1['url']}"
    # The query string should contain our test argument
    assert f"foo={urllib.parse.quote(test_query_args['foo'])}" in json1["url"], "Query arg missing in URL"

    # args should match the query arguments sent
    assert json1["args"] == test_query_args, f"Args mismatch: {json1['args']}"

    # headers should include our custom header (case-insensitive)
    headers = json1["headers"]
    # HTTP headers are case-insensitive; httpbin returns capitalized header names
    assert "X-Test-Header" in headers, "Custom header missing in response"
    assert headers["X-Test-Header"] == test_header["X-Test-Header"], "Header value mismatch"

    # form should contain the form data we sent
    assert json1["form"] == test_form, f"Form data mismatch: {json1['form']}"

    # data is the raw multipart body; we check that it contains the form field and file content
    # The exact format is implementation-dependent, so we only check for substrings
    raw_data = json1["data"]
    assert isinstance(raw_data, str), "Data field is not a string"
    assert test_form["form_field"] in raw_data, "Form field missing in raw data"
    assert test_file_content in raw_data, "File content missing in raw data"

    # files should contain the uploaded file with its content
    files = json1["files"]
    assert test_file_name in files, "Uploaded file missing in response"
    # The file content may be returned as-is or with surrounding quotes; check for substring
    assert test_file_content in files[test_file_name], "File content mismatch in response"

    # json should be None because we didn't send JSON payload
    assert json1["json"] is None, f"Expected json to be None, got {json1['json']}"

    # origin should be a non-empty string (IP address)
    assert isinstance(json1["origin"], str) and json1["origin"], "Origin is missing or empty"

    # Second request: JSON payload, custom header
    response2 = requests.post(
        f"{BASE_URL}/post",
        headers=test_header,
        json=test_json,
        timeout=20,
    )
    assert 200 <= response2.status_code < 300, f"Unexpected status code: {response2.status_code}"
    json2 = response2.json()
    assert set(json2.keys()) == EXPECTED_KEYS, f"Unexpected keys: {set(json2.keys())}"

    # url should be the base URL without query string
    assert json2["url"] == f"{BASE_URL}/post", f"Unexpected URL: {json2['url']}"

    # args should be empty
    assert json2["args"] == {}, f"Expected empty args, got {json2['args']}"

    # headers should include our custom header
    headers2 = json2["headers"]
    assert "X-Test-Header" in headers2, "Custom header missing in response"
    assert headers2["X-Test-Header"] == test_header["X-Test-Header"], "Header value mismatch"

    # form should be empty
    assert json2["form"] == {}, f"Expected empty form, got {json2['form']}"

    # data should contain the JSON string we sent
    raw_data2 = json2["data"]
    assert isinstance(raw_data2, str), "Data field is not a string"
    # The JSON string may be pretty-printed; check for key-value substring
    assert f"\"json_key\":\"{test_json['json_key']}\"" in raw_data2, "JSON payload missing in raw data"

    # files should be empty
    assert json2["files"] == {}, f"Expected empty files, got {json2['files']}"

    # json should match the payload we sent
    assert json2["json"] == test_json, f"JSON payload mismatch: {json2['json']}"

    # origin should be a non-empty string
    assert isinstance(json2["origin"], str) and json2["origin"], "Origin is missing or empty"

    # Note: The exact format of multipart data and file content in the response may vary
    # between implementations. The test checks for the presence of expected substrings
    # rather than exact matches to accommodate such variations.
