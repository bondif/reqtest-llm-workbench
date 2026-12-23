import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_create_without_title():
    """
    The system shall render 'Title is required.' when POST /create omits the title field.
    """
    url = f"{BASE_URL}/create"
    # Send an empty JSON body to omit the title field
    payload = {}
    response = requests.post(url, json=payload, timeout=20)

    # The service should respond with a client error status code (4xx)
    assert 400 <= response.status_code < 500, (
        f"Expected a 4xx status code, got {response.status_code}"
    )

    # The response body should contain the specific error message
    assert (
        "Title is required." in response.text
    ), f"Expected error message 'Title is required.' not found in response: {response.text}"
