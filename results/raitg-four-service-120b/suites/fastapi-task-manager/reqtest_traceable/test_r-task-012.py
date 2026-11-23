import pytest
import requests
import uuid

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def create_task():
    """
    Helper to create a task using POST /tasks.
    The OpenAPI spec is not provided, so we assume the endpoint exists
    and returns a JSON object containing an 'id' field.
    """
    payload = {
        "title": f"Initial Title {uuid.uuid4()}",
        "description": "Initial description",
        "completed": False,
    }
    resp = requests.post(f"{BASE_URL}/tasks", json=payload, timeout=TIMEOUT)
    # The response code is not documented; we proceed if JSON contains an 'id'.
    data = resp.json()
    return data["id"], payload


def get_task(task_id):
    """
    Helper to retrieve a task using GET /tasks/{task_id}.
    The endpoint is assumed to exist and return the full task representation.
    """
    resp = requests.get(f"{BASE_URL}/tasks/{task_id}", timeout=TIMEOUT)
    return resp.json()


def test_put_partial_payload_leaves_omitted_fields_unchanged():
    # Arrange: create a task with known fields
    task_id, original_payload = create_task()

    # Act: send a partial payload (only 'title') via PUT
    new_title = f"Updated Title {uuid.uuid4()}"
    partial_payload = {"title": new_title}
    put_resp = requests.put(
        f"{BASE_URL}/tasks/{task_id}",
        json=partial_payload,
        timeout=TIMEOUT,
    )
    # The OpenAPI spec does not document success codes for this operation,
    # so we do not assert a specific status code. We assume the request succeeded
    # if the subsequent GET reflects the update.

    # Assert: omitted fields ('description' and 'completed') remain unchanged
    updated_task = get_task(task_id)

    assert updated_task["title"] == new_title, "Title should be updated by partial PUT"
    assert (
        updated_task["description"] == original_payload["description"]
    ), "Description should remain unchanged when omitted from payload"
    assert (
        updated_task["completed"] == original_payload["completed"]
    ), "Completed flag should remain unchanged when omitted from payload"
    
    # Cleanup (optional): delete the task if the service provides DELETE
    # This is not required by the requirement and thus not asserted.
    try:
        requests.delete(f"{BASE_URL}/tasks/{task_id}", timeout=TIMEOUT)
    except Exception:
        pass  # ignore cleanup errors in test environment
