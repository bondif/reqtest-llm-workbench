import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_create_task_returns_201_and_created_body():
    """
    The system shall create a new task and respond with HTTP 201 and the created task body
    when POST /tasks/ receives a valid TaskCreate payload.
    """
    # Unique test data for this run
    payload = {
        "title": "Test Task 20231011-unique",
        "description": "A unique description for testing task creation."
    }

    response = requests.post(
        f"{BASE_URL}/tasks/",
        json=payload,
        timeout=TIMEOUT
    )

    # Assert the response status code is the documented success code 201
    assert response.status_code == 201, f"Expected status code 201, got {response.status_code}"

    # The response body should be JSON representing the created task
    try:
        body = response.json()
    except ValueError:
        pytest.fail("Response body is not valid JSON")

    assert isinstance(body, dict), "Response JSON should be an object"

    # The created task body must contain at least the fields we sent
    for key, value in payload.items():
        assert key in body, f"Response body missing expected field '{key}'"
        assert body[key] == value, f"Field '{key}' value mismatch: expected {value!r}, got {body.get(key)!r}"

    # NOTE: The presence of an 'id' field or other server‑generated fields is not documented
    # in the requirement, so we do not assert on them here. If such fields are required,
    # they should be added to the specification.
