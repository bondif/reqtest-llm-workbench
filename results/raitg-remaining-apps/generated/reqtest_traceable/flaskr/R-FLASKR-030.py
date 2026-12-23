import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_get_delete_returns_405():
    """
    The system shall respond with HTTP 405 when GET is used on /<id>/delete.
    """
    # Use a unique test identifier to avoid accidental collisions with real data
    test_id = "test-unique-id-12345"
    url = f"{BASE_URL}/{test_id}/delete"

    # Perform the GET request with a finite timeout to avoid hanging
    response = requests.get(url, timeout=20)

    # Assert that the response status code is 405 as required
    assert response.status_code == 405, (
        f"Expected status code 405 for GET /{test_id}/delete, "
        f"but received {response.status_code}"
    )
