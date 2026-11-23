import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _is_success(status_code: int) -> bool:
    """Return True if the status code is a documented successful 2xx code.

    The OpenAPI spec is empty, so we conservatively treat any 2xx as success.
    """
    return 200 <= status_code < 300


def _extract_body(resp: requests.Response):
    """Return JSON body if possible, otherwise raw text."""
    try:
        return resp.json()
    except ValueError:
        return resp.text


def test_put_idempotent_same_body_same_task():
    """
    The system shall produce the same terminal state when PUT is repeated with the same
    body for the same task_id.

    This test:
    1. Generates a unique task_id.
    2. Sends a PUT request with a specific JSON payload.
    3. Sends the same PUT request again with the identical payload.
    4. Asserts both responses are successful (any 2xx).
    5. Asserts the terminal state (response body) is identical.
    """
    task_id = str(uuid.uuid4())
    url = f"{BASE_URL}/tasks/{task_id}"

    payload = {
        "title": "Sample Task",
        "description": "Idempotency test payload",
        "completed": False,
    }

    # First PUT
    first_resp = requests.put(url, json=payload, timeout=TIMEOUT)
    assert _is_success(first_resp.status_code), f"First PUT failed with status {first_resp.status_code}"

    # Second PUT with the same body
    second_resp = requests.put(url, json=payload, timeout=TIMEOUT)
    assert _is_success(second_resp.status_code), f"Second PUT failed with status {second_resp.status_code}"

    # Compare terminal state
    first_body = _extract_body(first_resp)
    second_body = _extract_body(second_resp)

    # If both bodies are JSON-serializable structures, compare them directly.
    # Otherwise fall back to raw text comparison.
    assert first_body == second_body, (
        "Terminal state differs between repeated PUTs with identical payloads: "
        f"{first_body!r} != {second_body!r}"
    )
