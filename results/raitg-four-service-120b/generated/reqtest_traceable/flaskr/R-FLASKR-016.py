import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_create_missing_title_shows_error_message():
    """
    The system shall render 'Title is required.' when POST /create omits the title field.
    """
    url = f"{BASE_URL}/create"
    # Payload deliberately omits the 'title' field.
    payload = {
        # other fields could be added here if known; none are required for this test.
    }

    response = requests.post(url, json=payload, timeout=TIMEOUT)

    # The OpenAPI spec does not document expected status codes for this error case,
    # so we only assert that the response body contains the required message.
    assert "Title is required." in response.text, (
        f"Expected error message not found in response body. "
        f"Response status: {response.status_code}, body: {response.text}"
    )
