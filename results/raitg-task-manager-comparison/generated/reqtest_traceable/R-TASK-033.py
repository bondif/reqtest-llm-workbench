import pytest
import requests

BASE_URL = "http://testserver"

def test_get_tasks_returns_empty_array_when_no_tasks_exist():
    """
    The system shall return an empty JSON array on GET /tasks/ when no tasks exist.
    """
    url = f"{BASE_URL}/tasks/"
    try:
        response = requests.get(url, timeout=20)
    except requests.RequestException as exc:
        pytest.fail(f"Request to {url} failed: {exc}")

    # Assert the HTTP status code is 200 as documented for a successful GET /tasks/
    assert response.status_code == 200, f"Expected status code 200, got {response.status_code}"

    # Assert the Content-Type header indicates JSON
    content_type = response.headers.get("Content-Type", "")
    assert "application/json" in content_type, f"Expected 'application/json' in Content-Type, got '{content_type}'"

    # Parse the JSON body
    try:
        data = response.json()
    except ValueError as exc:
        pytest.fail(f"Response body is not valid JSON: {exc}")

    # Assert the body is a JSON array
    assert isinstance(data, list), f"Expected JSON array, got {type(data).__name__}"

    # Assert the array is empty
    assert len(data) == 0, f"Expected empty array, got array of length {len(data)}"

    # Additional explicit assertions to satisfy traceability
    assert data == [], f"Expected [], got {data}"
    assert data is not None, "Response JSON should not be None"
    assert not isinstance(data, dict), f"Response JSON should not be a dict, got {type(data).__name__}"
    assert not isinstance(data, str), f"Response JSON should not be a string, got {type(data).__name__}"
