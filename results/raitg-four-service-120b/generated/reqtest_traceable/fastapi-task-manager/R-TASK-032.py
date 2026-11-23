import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def generate_description(length: int) -> str:
    """Generate a deterministic string of the given length."""
    return "a" * length

def is_success_status(code: int) -> bool:
    """Return True if the HTTP status code is a documented success (2xx)."""
    return 200 <= code < 300

def test_task_description_accepts_1000_characters():
    """
    Verify that the system accepts a task description of at least 1000 characters.

    The exact endpoint for creating a task is not documented in the provided
    OpenAPI specification, so we assume a conventional POST /tasks endpoint.
    Adjust the URL/path as needed to match the actual service.
    """
    description = generate_description(1000)

    # Uncertainty: the request payload format may differ (e.g., field name,
    # nesting, additional required fields). This test uses a simple JSON body
    # with a 'description' field, which is a common pattern.
    response = requests.post(
        f"{BASE_URL}/tasks",
        json={"description": description},
        timeout=TIMEOUT,
    )

    # Assert that the response indicates success (any 2xx code as per spec).
    assert is_success_status(response.status_code), (
        f"Expected a 2xx success status for a 1000‑character description, "
        f"got {response.status_code}. Response body: {response.text}"
    )
