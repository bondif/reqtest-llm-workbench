import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_put_endpoint_returns_all_required_fields():
    """
    Verify that PUT /put returns a JSON object containing the required keys:
    url, args, headers, form, data, files, json, and origin.
    """
    # Unique test data
    query_params = {"test_arg": "value123"}
    custom_headers = {"X-Custom-Header": "custom-value-456"}
    json_payload = {"key": "value789"}

    # Perform the request
    response = requests.put(
        f"{BASE_URL}/put",
        params=query_params,
        headers=custom_headers,
        json=json_payload,
        timeout=TIMEOUT,
    )

    # Accept any documented successful 2xx response (spec is empty, so any 2xx is acceptable)
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # Ensure the response is JSON
    try:
        resp_json = response.json()
    except ValueError as exc:
        pytest.fail(f"Response is not valid JSON: {exc}")

    # Required top‑level fields
    required_fields = ["url", "args", "headers", "form", "data", "files", "json", "origin"]
    for field in required_fields:
        assert field in resp_json, f"Missing required field '{field}' in response JSON"

    # Basic type checks (these are inferred from typical behavior; adjust if service differs)
    assert isinstance(resp_json["url"], str), "Field 'url' should be a string"
    assert isinstance(resp_json["args"], dict), "Field 'args' should be a dict"
    assert isinstance(resp_json["headers"], dict), "Field 'headers' should be a dict"
    assert isinstance(resp_json["form"], dict), "Field 'form' should be a dict"
    assert isinstance(resp_json["data"], str), "Field 'data' should be a string"
    assert isinstance(resp_json["files"], dict), "Field 'files' should be a dict"
    # 'json' may be None if no JSON body was sent; here we sent one, so we expect a dict
    if resp_json["json"] is not None:
        assert isinstance(resp_json["json"], dict), "Field 'json' should be a dict when present"
    assert isinstance(resp_json["origin"], str), "Field 'origin' should be a string"

    # Uncertainty note:
    # The requirement does not specify that the returned values must echo the request data.
    # Therefore we only assert presence and basic types, not exact content equality.
