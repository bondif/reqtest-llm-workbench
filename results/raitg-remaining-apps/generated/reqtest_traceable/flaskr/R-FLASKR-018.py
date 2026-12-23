import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_missing_title_returns_error():
    """
    The system shall render 'Title is required.' when POST /<id>/update omits the title.
    """
    # Note: We assume id=1 exists; if not, the test may fail due to a 404 response
    # rather than the missing title error. This is an uncertainty that cannot be
    # resolved without additional API documentation.
    url = f"{BASE_URL}/1/update"
    payload = {}  # title omitted
    response = requests.post(url, json=payload, timeout=20)
    assert "Title is required." in response.text, (
        f"Expected error message not found in response: {response.text}"
    )
