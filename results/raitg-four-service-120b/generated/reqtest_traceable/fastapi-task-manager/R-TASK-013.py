import pytest
import requests
from typing import Any, Dict

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def is_success_status(code: int) -> bool:
    """Return True if the HTTP status code is a 2xx success code."""
    return 200 <= code < 300


@pytest.fixture(scope="function")
def created_task_id() -> str:
    """
    Create a task that can be deleted in the test.

    The OpenAPI spec is empty, so the exact request/response contract is unknown.
    We assume a POST /tasks endpoint exists and returns a JSON body containing an
    ``id`` field for the newly created task. If the endpoint or the ``id`` field
    is missing, the fixture will raise an exception, causing the test to fail,
    which is appropriate because the DELETE test cannot be performed without a
    valid task identifier.
    """
    payload: Dict[str, Any] = {"title": "pytest temporary task"}
    try:
        response = requests.post(
            f"{BASE_URL}/tasks",
            json=payload,
            timeout=TIMEOUT,
        )
    except requests.RequestException as exc:
        pytest.fail(f"Failed to create a task for deletion: {exc}")

    assert is_success_status(response.status_code), (
        f"Task creation did not return a success status code, got {response.status_code}"
    )
    # The response body format is not documented; we attempt to extract an ``id``.
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Task creation response is not valid JSON")

    if "id" not in data:
        pytest.fail("Task creation response JSON does not contain an 'id' field")
    return str(data["id"])


def test_delete_task_returns_confirmation_body(created_task_id: str) -> None:
    """
    Verify that DELETE /tasks/{task_id} deletes the task and returns a confirmation body.

    Assertions:
    1. The response status code is a 2xx success code (any documented success code is acceptable).
    2. The response body is non‑empty, indicating a confirmation payload.
    """
    delete_url = f"{BASE_URL}/tasks/{created_task_id}"
    try:
        response = requests.delete(delete_url, timeout=TIMEOUT)
    except requests.RequestException as exc:
        pytest.fail(f"DELETE request failed: {exc}")

    # Assertion 1: success status code
    assert is_success_status(response.status_code), (
        f"DELETE returned non‑success status code {response.status_code}"
    )

    # Assertion 2: confirmation body present
    # The exact structure is not defined; we only require that something is returned.
    assert response.content, "DELETE response body is empty; expected confirmation payload"
