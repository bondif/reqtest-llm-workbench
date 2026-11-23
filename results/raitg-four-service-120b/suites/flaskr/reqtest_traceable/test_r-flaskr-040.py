import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_missing_title_is_rejected():
    """
    The system shall reject POST /<id>/update with a missing title, rendering an error.
    Since the OpenAPI spec does not document the exact error response,
    we assert that the response is not a successful 2xx status code.
    """
    test_id = "12345"  # unique test identifier
    url = f"{BASE_URL}/{test_id}/update"

    # Payload deliberately omits the required 'title' field.
    payload = {
        # other fields could be added here if known; currently empty per requirement
    }

    response = requests.post(url, json=payload, timeout=TIMEOUT)

    # Assert that the request was not successful (i.e., not a 2xx response).
    # This captures the requirement that the operation must be rejected.
    assert not (200 <= response.status_code < 300), (
        f"Expected a non-2xx error response for missing title, got {response.status_code}"
    )
