import pytest
import requests

BASE_URL = "http://testserver"

def test_create_task_missing_title_returns_422():
    """
    The system shall respond with HTTP 422 when the title field of POST /tasks/ is missing.
    """
    url = f"{BASE_URL}/tasks/"
    # Send a request without the required 'title' field
    payload = {"description": "A task without a title"}
    response = requests.post(url, json=payload, timeout=20)

    # Assert that the response status code is 422 as specified in the OpenAPI spec
    assert response.status_code == 422, (
        f"Expected status code 422 for missing title, got {response.status_code}"
    )

    # The 422 response should contain a JSON body with a 'detail' field as per the spec
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response body is not valid JSON")

    assert "detail" in data, "Expected 'detail' field in 422 response JSON"
    # The 'detail' field should be a list of validation errors
    assert isinstance(data["detail"], list), "'detail' field should be a list"
    # Each item in the list should be a dict containing at least 'loc', 'msg', and 'type'
    for error in data["detail"]:
        assert isinstance(error, dict), "Each validation error should be a dict"
        assert {"loc", "msg", "type"}.issubset(error.keys()), (
            "Validation error dict missing required keys"
        )
