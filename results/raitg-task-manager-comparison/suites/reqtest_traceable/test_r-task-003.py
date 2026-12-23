import pytest
import requests

BASE_URL = "http://testserver"

def test_create_task_title_not_string_returns_422():
    """
    The system shall respond with HTTP 422 when the title field is not a string.
    """
    url = f"{BASE_URL}/tasks/"
    payload = {"title": 123}  # title is an integer, not a string
    response = requests.post(url, json=payload, timeout=20)

    # Assert that the response status code is 422 (validation error)
    assert response.status_code == 422, (
        f"Expected status code 422 for non-string title, got {response.status_code}"
    )

    # Parse the JSON response
    try:
        resp_json = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    # The 422 response should contain a 'detail' field as per the OpenAPI spec
    assert "detail" in resp_json, "Response JSON missing 'detail' field"
    assert isinstance(resp_json["detail"], list), "'detail' field is not a list"
    assert len(resp_json["detail"]) > 0, "'detail' list is empty"

    # At least one validation error should refer to the 'title' field
    title_error_found = any(
        isinstance(error.get("loc"), list) and "title" in error.get("loc")
        for error in resp_json["detail"]
    )
    assert title_error_found, (
        "No validation error found for the 'title' field in the response"
    )
