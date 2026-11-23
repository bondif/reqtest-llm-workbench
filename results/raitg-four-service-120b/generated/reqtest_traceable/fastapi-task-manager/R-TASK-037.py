import uuid

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TASKS_ENDPOINT = f"{BASE_URL}/tasks/"
TIMEOUT = 20  # seconds


def test_post_tasks_trims_title_whitespace():
    """
    Verify that the service trims leading and trailing whitespace from the
    ``title`` field when creating a task via POST /tasks/.

    The OpenAPI specification does not document response codes for this
    operation, so we assert that any 2xx status is acceptable.
    """
    # Create a unique title with surrounding whitespace.
    raw_title = f"  {uuid.uuid4()}  "
    expected_title = raw_title.strip()

    # Send the request.
    response = requests.post(
        TASKS_ENDPOINT,
        json={"title": raw_title},
        timeout=TIMEOUT,
    )

    # The service should respond with a successful 2xx status code.
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # The response body should contain the trimmed title.
    # (Assuming the API returns the created task representation.)
    data = response.json()
    assert "title" in data, "Response JSON does not contain a 'title' field"
    assert data["title"] == expected_title, (
        f"Title was not trimmed. Expected '{expected_title}', got '{data['title']}'"
    )
