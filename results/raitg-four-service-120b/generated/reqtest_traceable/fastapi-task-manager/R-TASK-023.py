import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def create_item():
    """
    Create a new item using a POST request.
    The exact endpoint and payload are not documented in the provided OpenAPI spec,
    so we assume a generic '/items' collection endpoint that accepts JSON data.
    Adjust the URL and payload as needed for the actual service.
    """
    url = f"{BASE_URL}/items"
    payload = {"name": f"test-item-{uuid.uuid4()}"}
    response = requests.post(url, json=payload, timeout=TIMEOUT)
    response.raise_for_status()  # Expect a 2xx success code
    # Assume the created resource ID is returned in the JSON body under 'id'
    return response.json().get("id")


def delete_item(item_id):
    """
    Delete the item with the given ID.
    The exact endpoint is assumed to be '/items/{id}'.
    Any documented 2xx response is considered a successful deletion.
    """
    url = f"{BASE_URL}/items/{item_id}"
    response = requests.delete(url, timeout=TIMEOUT)
    # Accept any 2xx status code as success per requirement
    assert 200 <= response.status_code < 300, f"Unexpected delete status: {response.status_code}"


def get_item(item_id):
    """
    Retrieve the item with the given ID.
    """
    url = f"{BASE_URL}/items/{item_id}"
    return requests.get(url, timeout=TIMEOUT)


@pytest.fixture(scope="function")
def fresh_item():
    """
    Fixture that creates a new item before each test and ensures cleanup.
    """
    item_id = create_item()
    yield item_id
    # Attempt cleanup in case the test failed before deletion
    try:
        delete_item(item_id)
    except Exception:
        pass  # Ignore cleanup errors


def test_deleted_item_returns_404(fresh_item):
    """
    Verify that after deleting an item, a subsequent GET request returns 404.
    """
    item_id = fresh_item

    # Delete the item
    delete_item(item_id)

    # Attempt to retrieve the deleted item
    response = get_item(item_id)

    # Requirement: subsequent GET must return 404 for the deleted id
    assert response.status_code == 404, (
        f"Expected 404 after deletion, got {response.status_code}"
    )
