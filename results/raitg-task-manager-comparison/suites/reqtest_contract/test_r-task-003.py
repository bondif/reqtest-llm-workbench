import requests
import pytest

BASE_URL = "http://testserver"

def test_create_task_title_not_string_returns_422():
    """
    The system shall respond with HTTP 422 when the title field is not a string.
    This test sends a POST request to /tasks/ with a non-string title (integer)
    and asserts that the response status code is 422 as documented in the
    OpenAPI specification.
    """
    url = f"{BASE_URL}/tasks/"
    payload = {"title": 123}  # title is not a string, should trigger validation error
    response = requests.post(url, json=payload, timeout=20)
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"
