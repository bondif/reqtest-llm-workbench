import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_get_delete_endpoint_returns_405():
    """
    Verify that using GET on the /<id>/delete endpoint returns HTTP 405.
    """
    # Unique test identifier; the actual existence of the resource is not relevant for this requirement.
    sample_id = "test-id-unique-12345"
    url = f"{BASE_URL}/{sample_id}/delete"

    response = requests.get(url, timeout=20)

    assert response.status_code == 405, (
        f"Expected HTTP 405 Method Not Allowed for GET on /{{id}}/delete, "
        f"but received {response.status_code}"
    )
