import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def test_utf8_task_title_is_preserved():
    """
    Verify that the service accepts a task title containing UTF-8 characters
    and returns the same title unchanged in the response.
    """
    # Uncertainty: the exact endpoint for creating a task is not documented.
    # This test assumes a POST endpoint at /tasks that accepts a JSON body
    # with a 'title' field and returns the created task as JSON.
    endpoint = f"{BASE_URL}/tasks"
    utf8_title = "Привет мир 🌍 任务标题🚀"

    payload = {"title": utf8_title}
    response = requests.post(endpoint, json=payload, timeout=TIMEOUT)

    # Assert that the response indicates success (any 2xx code).
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # Attempt to parse JSON; if the service does not return JSON, this will raise.
    data = response.json()

    # Assert that the returned title matches the sent UTF-8 title.
    assert "title" in data, "Response JSON does not contain 'title' field"
    assert data["title"] == utf8_title, "Returned title does not match the UTF-8 input"
