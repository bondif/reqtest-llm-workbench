import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_accept_application_json_serializes_response_as_json():
    """
    The system shall respect an Accept: application/json request header by serialising responses as JSON.
    """
    # Note: This test assumes that the root endpoint (/) returns JSON when Accept: application/json is set,
    # as no OpenAPI spec is provided.
    url = f"{BASE_URL}/"
    headers = {"Accept": "application/json"}
    response = requests.get(url, headers=headers, timeout=20)

    # Assert that the response status code is a documented success code (any 2xx).
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # Assert that the Content-Type header indicates JSON.
    content_type = response.headers.get("Content-Type", "")
    assert "application/json" in content_type, f"Content-Type does not indicate JSON: {content_type}"

    # Assert that the response body can be parsed as JSON.
    try:
        response.json()
    except ValueError as e:
        pytest.fail(f"Response body is not valid JSON: {e}")
