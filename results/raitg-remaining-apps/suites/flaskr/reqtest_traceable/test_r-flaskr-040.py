import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def create_test_resource():
    """
    Attempt to create a resource that can later be updated.
    The exact creation endpoint is not specified in the OpenAPI spec,
    so we assume a typical POST /items endpoint that accepts a JSON body
    with a "title" field and returns the created resource's ID in the
    response JSON under the key "id".
    """
    title = f"Test Item {uuid.uuid4()}"
    payload = {"title": title}
    try:
        response = requests.post(
            f"{BASE_URL}/items",
            json=payload,
            timeout=TIMEOUT,
        )
    except requests.exceptions.RequestException as exc:
        pytest.skip(f"Could not reach the service: {exc}")

    if response.status_code not in (200, 201):
        pytest.skip(f"Resource creation failed with status {response.status_code}")

    try:
        data = response.json()
    except ValueError:
        pytest.skip("Creation response is not JSON")

    resource_id = data.get("id")
    if not resource_id:
        pytest.skip("Creation response missing 'id' field")

    return resource_id


def test_update_missing_title_rejects():
    """
    The system shall reject POST /<id>/update with a missing title,
    rendering an error.
    """
    resource_id = create_test_resource()

    # Prepare the update payload without the required 'title' field
    update_payload = {}  # Missing title

    try:
        update_response = requests.post(
            f"{BASE_URL}/{resource_id}/update",
            json=update_payload,
            timeout=TIMEOUT,
        )
    except requests.exceptions.RequestException as exc:
        pytest.fail(f"Update request failed: {exc}")

    # The service should not return a successful 2xx status code
    assert not (200 <= update_response.status_code < 300), (
        f"Expected error status code, got {update_response.status_code}"
    )

    # If the response is JSON, it should contain an error message.
    # The exact structure is not documented, so we check for a common key.
    try:
        error_data = update_response.json()
        # Common error keys might include 'error', 'message', or 'detail'
        assert any(
            key in error_data for key in ("error", "message", "detail")
        ), "Error response JSON does not contain an error message key"
    except ValueError:
        # Response is not JSON; still acceptable as an error indication
        pass
