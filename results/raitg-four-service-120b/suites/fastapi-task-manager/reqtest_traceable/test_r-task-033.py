import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_get_tasks_returns_empty_array_when_no_tasks():
    """
    The system shall return an empty JSON array on GET /tasks/ when no tasks exist.
    """
    url = f"{BASE_URL}/tasks/"
    response = requests.get(url, timeout=20)

    # Assert that the request succeeded with any 2xx status code.
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # Assert that the response body is valid JSON.
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    # Assert that the JSON payload is a list (array).
    assert isinstance(data, list), f"Response JSON is not a list: {type(data)}"

    # Assert that the list is empty when no tasks exist.
    assert len(data) == 0, f"Expected empty list, got {data}"
