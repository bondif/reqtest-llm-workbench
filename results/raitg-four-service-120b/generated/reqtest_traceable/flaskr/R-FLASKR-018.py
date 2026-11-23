import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_missing_title_error():
    """
    Verify that omitting the 'title' field in a POST to /<id>/update
    results in the response containing the required validation message.
    """
    # Unique identifier for the test; the actual value is not important for the requirement.
    test_id = "test-id-123"
    url = f"{BASE_URL}/{test_id}/update"

    # Send an empty JSON payload to simulate the missing title.
    response = requests.post(url, json={}, timeout=20)

    # The OpenAPI spec does not document the exact status code for this error,
    # so we only assert that the expected message appears in the response body.
    assert "Title is required." in response.text
