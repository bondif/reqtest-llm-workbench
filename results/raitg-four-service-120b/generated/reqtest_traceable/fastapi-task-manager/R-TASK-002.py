import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_post_tasks_missing_title_returns_422():
    """
    The system shall respond with HTTP 422 when the title field of POST /tasks/ is missing.
    """
    url = f"{BASE_URL}/tasks/"
    # Payload intentionally omits the required 'title' field.
    payload = {
        # other optional fields could be added here if known; none are required for this test.
    }

    response = requests.post(url, json=payload, timeout=20)

    # Assert that the response status code is 422 as required.
    assert response.status_code == 422, f"Expected status code 422, got {response.status_code}"
    # No further assertions are made because the OpenAPI spec does not document additional response details.
