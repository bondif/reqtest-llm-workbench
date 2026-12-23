import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_delete_players_collection_returns_405():
    """
    The system shall respond with HTTP 405 when using DELETE on /players/ (collection).
    """
    url = f"{BASE_URL}/players/"
    response = requests.delete(url, timeout=20)
    assert response.status_code == 405, (
        f"Expected status code 405 for DELETE /players/, "
        f"but got {response.status_code}"
    )
    # The OpenAPI spec does not specify the response body for this error,
    # so we only assert the status code.  If the service returns a different
    # success code (e.g., 200 or 204) this test will fail, indicating a defect.
