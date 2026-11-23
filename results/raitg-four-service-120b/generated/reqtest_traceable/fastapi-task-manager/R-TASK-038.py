import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def is_success(status_code: int) -> bool:
    """Return True for any documented 2xx success code."""
    return 200 <= status_code < 300


@pytest.fixture(scope="module")
def created_task():
    """
    Create a task to be used for the PUT‑ignore‑id test.
    The exact endpoint and payload are inferred from common REST conventions
    because the OpenAPI spec is empty. If the service does not support POST
    /tasks, this fixture will raise an error, which is acceptable as the test
    cannot be performed without a known task.
    """
    create_url = f"{BASE_URL}/tasks"
    payload = {
        "title": "original title",
        "description": "original description"
        # No 'id' field is sent; the service should generate one.
    }
    resp = requests.post(create_url, json=payload, timeout=TIMEOUT)
    assert is_success(resp.status_code), f"POST /tasks failed with {resp.status_code}"
    data = resp.json()
    # The service is expected to return the created object's identifier.
    # The exact field name is uncertain; common names are 'id' or 'task_id'.
    task_id = data.get("id") or data.get("task_id")
    assert task_id is not None, "Response JSON does not contain an identifier"
    return {"id": task_id, "original": payload}


def test_put_ignores_id_field(created_task):
    """
    Verify that a PUT request to /tasks/{id} ignores any 'id' field present
    in the request body and only mutates the task identified by the URL.
    """
    task_id = created_task["id"]
    put_url = f"{BASE_URL}/tasks/{task_id}"

    # Prepare a payload that includes a conflicting 'id' value.
    conflicting_id = task_id + 9999  # Use a value unlikely to exist.
    put_payload = {
        "id": conflicting_id,               # This should be ignored by the service.
        "title": "updated title",           # Change a mutable field.
        "description": "original description"
    }

    # Perform the PUT request.
    put_resp = requests.put(put_url, json=put_payload, timeout=TIMEOUT)
    assert is_success(put_resp.status_code), (
        f"PUT /tasks/{{id}} returned unexpected status {put_resp.status_code}"
    )

    # Retrieve the task after the update.
    get_resp = requests.get(put_url, timeout=TIMEOUT)
    assert is_success(get_resp.status_code), (
        f"GET after PUT returned unexpected status {get_resp.status_code}"
    )
    task_data = get_resp.json()

    # Assert that the mutable field was updated.
    assert task_data.get("title") == "updated title", (
        "Task title was not updated by PUT"
    )

    # Assert that the 'id' of the resource remains the one from the URL,
    # i.e., the service ignored the 'id' supplied in the body.
    returned_id = task_data.get("id") or task_data.get("task_id")
    assert returned_id == task_id, (
        f"Service did not ignore body 'id'; expected {task_id}, got {returned_id}"
    )

    # Optional: verify that no new task was created with the conflicting id.
    # The existence of such an endpoint is uncertain; if the service returns 404,
    # that confirms the id was ignored. If it returns 2xx, the requirement is violated.
    conflict_url = f"{BASE_URL}/tasks/{conflicting_id}"
    conflict_resp = requests.get(conflict_url, timeout=TIMEOUT)
    if is_success(conflict_resp.status_code):
        pytest.fail(
            f"Service created or returned a task for the ignored id {conflicting_id}"
        )
    # If the response is not a success (e.g., 404), the requirement is satisfied.
