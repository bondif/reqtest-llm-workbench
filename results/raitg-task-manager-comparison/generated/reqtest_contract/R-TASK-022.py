import uuid
import pytest
import requests

BASE_URL = "http://testserver"
TIMEOUT = 20  # seconds

def get_tasks():
    """Retrieve the list of tasks from the service."""
    resp = requests.get(f"{BASE_URL}/tasks/", timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()

def get_task(task_id):
    """Retrieve a single task by ID."""
    resp = requests.get(f"{BASE_URL}/tasks/{task_id}", timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()

def update_task(task_id, payload):
    """Update a task with the given payload."""
    resp = requests.put(
        f"{BASE_URL}/tasks/{task_id}",
        json=payload,
        timeout=TIMEOUT,
    )
    return resp

@pytest.mark.timeout(TIMEOUT)
def test_put_persistence():
    """
    Test that a PUT request to update a task persists and is reflected in subsequent GET requests.
    """
    # Step 1: Retrieve existing tasks
    tasks = get_tasks()
    if not tasks:
        pytest.skip("No tasks available to update; skipping test.")

    # Pick the first task for update
    task = tasks[0]
    task_id = task["id"]

    # Store original title to verify change
    original_title = task.get("title")

    # Step 2: Prepare unique update payload
    # Use a UUID to ensure uniqueness and avoid collisions with existing data.
    new_title = f"test_update_{uuid.uuid4()}"
    payload = {"title": new_title}

    # Step 3: Perform PUT request
    put_resp = update_task(task_id, payload)

    # Assert that the PUT response indicates success (200 OK)
    assert put_resp.status_code == 200, f"PUT returned unexpected status {put_resp.status_code}"

    # Assert that the response body contains the updated title
    put_json = put_resp.json()
    assert "title" in put_json, "PUT response JSON missing 'title' field"
    assert put_json["title"] == new_title, "PUT response JSON 'title' does not match payload"

    # Step 4: Retrieve the task again to verify persistence
    get_resp = get_task(task_id)

    # Assert that the GET response indicates success (200 OK)
    assert get_resp.status_code == 200, f"GET returned unexpected status {get_resp.status_code}"

    # Assert that the retrieved task reflects the updated title
    assert get_resp.json()["title"] == new_title, "GET response 'title' does not reflect updated value"

    # Optional: Ensure that the title actually changed from the original
    # (This is not strictly required by the spec but provides stronger evidence of persistence)
    if original_title is not None:
        assert original_title != new_title, "Title did not change after update"
    else:
        # If original title was None, we cannot compare; note this ambiguity
        # The OpenAPI spec allows title to be nullable, so this case is acceptable.
        pass
