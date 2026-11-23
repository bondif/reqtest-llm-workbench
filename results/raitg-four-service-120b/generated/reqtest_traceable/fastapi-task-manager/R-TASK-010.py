import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _is_success(status_code: int) -> bool:
    """Return True if the status code is any documented 2xx code.
    Since the OpenAPI spec is empty, we treat any 2xx as success."""
    return 200 <= status_code < 300


@pytest.fixture(scope="function")
def created_task():
    """Create a task to be used in the update test.
    The exact fields and endpoint are not documented in the provided OpenAPI spec,
    so we assume a typical POST /tasks endpoint that accepts a JSON body with
    'title' and 'description' fields and returns the created object including an 'id'."""
    payload = {
        "title": "Initial Title",
        "description": "Initial description for testing."
    }
    response = requests.post(
        f"{BASE_URL}/tasks",
        json=payload,
        timeout=TIMEOUT,
    )
    assert _is_success(response.status_code), f"Task creation failed with status {response.status_code}"
    data = response.json()
    # Expect the created object to contain an identifier; the exact key is uncertain.
    # Common conventions use 'id' or 'task_id'.
    task_id = data.get("id") or data.get("task_id")
    assert task_id is not None, "Created task response does not contain an identifier"
    return {"id": task_id, "original": data}


def test_update_task_mutable_fields(created_task):
    """The system shall update mutable fields of the task and return the updated object
    when PUT /tasks/{task_id} is called with a valid body."""
    task_id = created_task["id"]

    # Define new values for mutable fields. The exact mutable fields are not specified,
    # so we choose 'title' and 'description' as typical mutable attributes.
    update_payload = {
        "title": "Updated Title",
        "description": "Updated description after PUT."
    }

    put_response = requests.put(
        f"{BASE_URL}/tasks/{task_id}",
        json=update_payload,
        timeout=TIMEOUT,
    )
    assert _is_success(put_response.status_code), (
        f"PUT request failed with status {put_response.status_code}"
    )

    updated_task = put_response.json()

    # Assert that the response contains the updated fields with the new values.
    for key, expected_value in update_payload.items():
        assert (
            key in updated_task
        ), f"Updated task response missing expected field '{key}'"
        assert (
            updated_task[key] == expected_value
        ), f"Field '{key}' not updated correctly: expected '{expected_value}', got '{updated_task[key]}'"

    # Optionally, verify that the task identifier remains unchanged.
    # The identifier key is uncertain; we check common possibilities.
    identifier_keys = ["id", "task_id"]
    for id_key in identifier_keys:
        if id_key in updated_task:
            assert (
                updated_task[id_key] == task_id
            ), f"Task identifier changed after update (expected {task_id}, got {updated_task[id_key]})"
            break
    else:
        pytest.fail("Updated task response does not contain an identifier field (e.g., 'id' or 'task_id')")
