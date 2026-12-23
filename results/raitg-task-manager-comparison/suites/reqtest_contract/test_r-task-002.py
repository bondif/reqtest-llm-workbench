import requests
import pytest

BASE_URL = "http://testserver"

def test_create_task_missing_title():
    """
    The system shall respond with HTTP 422 when the title field of POST /tasks/ is missing.
    """
    url = f"{BASE_URL}/tasks/"
    # Payload intentionally omits the required 'title' field
    payload = {}
    response = requests.post(url, json=payload, timeout=20)
    assert response.status_code == 422, f"Expected status code 422, got {response.status_code}"
