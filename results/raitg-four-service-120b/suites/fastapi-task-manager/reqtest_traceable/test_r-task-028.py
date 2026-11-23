import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_subsequent_delete_returns_404():
    """
    Verify that after a successful DELETE of a task, a subsequent DELETE on the same
    task_id returns HTTP 404 as required.

    The test assumes a typical REST pattern where a task can be created via POST
    to /tasks and identified by an 'id' field in the JSON response. If the service
    uses a different endpoint or response schema, adjust the request accordingly.
    """
    # --- Create a new task -------------------------------------------------
    # Uncertainty: the exact creation endpoint and payload are not documented.
    # Adjust the URL, payload, and response parsing as needed for the actual API.
    create_resp = requests.post(
        f"{BASE_URL}/tasks",
        json={"title": "pytest temporary task", "description": "temp"},
        timeout=TIMEOUT,
    )
    # Any 2xx response is considered a successful creation per the requirement.
    assert 200 <= create_resp.status_code < 300, f"Task creation failed: {create_resp.status_code}"
    created_json = create_resp.json()
    # Uncertainty: the identifier field might be named differently.
    task_id = created_json.get("id") or created_json.get("task_id")
    assert task_id is not None, "Created task response does not contain an identifier"

    # --- First DELETE (expected to succeed) ---------------------------------
    first_del_resp = requests.delete(f"{BASE_URL}/tasks/{task_id}", timeout=TIMEOUT)
    assert 200 <= first_del_resp.status_code < 300, (
        f"First DELETE expected a successful 2xx code, got {first_del_resp.status_code}"
    )

    # --- Second DELETE (must return 404) ------------------------------------
    second_del_resp = requests.delete(f"{BASE_URL}/tasks/{task_id}", timeout=TIMEOUT)
    assert second_del_resp.status_code == 404, (
        f"Second DELETE expected 404, got {second_del_resp.status_code}"
    )
