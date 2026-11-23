import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

# NOTE: The OpenAPI specification provided is empty, so the exact resource path,
# request/response schemas, and expected status codes are not documented.
# The test below assumes a generic RESTful resource at /items/{id} that accepts
# JSON payloads via PUT and returns the current representation via GET.
# Adjust `RESOURCE_PATH` and payload structure as needed to match the actual API.

RESOURCE_PATH = "/items/1"  # <-- uncertain: replace with a valid endpoint if different


def is_success(status_code: int) -> bool:
    """Return True for any documented 2xx success code.
    Since the spec is empty, we treat any 2xx as acceptable."""
    return 200 <= status_code < 300


def test_put_persists_changes():
    # Unique test data to avoid collisions with existing data
    test_payload = {"test_field": "value_12345"}

    # Perform the PUT request to update the resource
    put_response = requests.put(
        f"{BASE_URL}{RESOURCE_PATH}",
        json=test_payload,
        timeout=TIMEOUT,
    )
    assert is_success(put_response.status_code), (
        f"PUT request failed with status {put_response.status_code}"
    )

    # Retrieve the resource with GET to verify persistence
    get_response = requests.get(
        f"{BASE_URL}{RESOURCE_PATH}",
        timeout=TIMEOUT,
    )
    assert is_success(get_response.status_code), (
        f"GET request failed with status {get_response.status_code}"
    )

    # The GET response should contain the data we just PUT
    try:
        response_json = get_response.json()
    except ValueError:
        pytest.fail("GET response is not valid JSON")

    # Assert that the persisted data matches the payload we sent.
    # This checks the requirement: "The system shall persist PUT changes so subsequent GET requests reflect the update."
    assert response_json.get("test_field") == test_payload["test_field"], (
        "GET response does not reflect the data sent in the PUT request"
    )
