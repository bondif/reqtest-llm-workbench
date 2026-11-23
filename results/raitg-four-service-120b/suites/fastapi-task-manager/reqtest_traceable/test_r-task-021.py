import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _post_task(task_data):
    """
    Helper to create a task.
    The endpoint and exact success status code are not documented in the provided OpenAPI spec,
    so we simply perform the request and return the parsed JSON (if any) without asserting on
    the status code.
    """
    response = requests.post(f"{BASE_URL}/tasks", json=task_data, timeout=TIMEOUT)
    # If the service returns JSON, use it; otherwise return an empty dict.
    try:
        return response.json()
    except ValueError:
        return {}


def _get_tasks():
    """
    Helper to retrieve the list of tasks.
    """
    response = requests.get(f"{BASE_URL}/tasks", timeout=TIMEOUT)
    try:
        return response.json()
    except ValueError:
        return []


def _get_task_by_id(task_id):
    """
    Helper to retrieve a single task by its identifier.
    """
    response = requests.get(f"{BASE_URL}/tasks/{task_id}", timeout=TIMEOUT)
    try:
        return response.json()
    except ValueError:
        return {}


def test_commit_new_task_is_persisted_across_requests():
    """
    The system shall commit new task rows so subsequent GET calls return them across requests.
    """
    # Create a unique task payload.
    unique_title = f"test-task-{uuid.uuid4()}"
    task_payload = {
        "title": unique_title,
        "description": "Integration test task",
        # Additional fields can be added here if the service expects them.
    }

    # Step 1: POST the new task.
    created_task = _post_task(task_payload)

    # Record uncertainty: the exact shape of the response (e.g., whether it contains an 'id')
    # is not defined in the OpenAPI spec, so we handle both possibilities.
    task_id = created_task.get("id") if isinstance(created_task, dict) else None

    # Step 2: GET the list of tasks and verify the newly created task appears.
    tasks_list = _get_tasks()
    assert isinstance(tasks_list, list), "GET /tasks should return a JSON list"

    # Look for a task with the unique title we just created.
    matching_tasks = [t for t in tasks_list if isinstance(t, dict) and t.get("title") == unique_title]
    assert matching_tasks, f"The created task with title '{unique_title}' was not found in the task list"

    # If the service returned an identifier, optionally verify that GET /tasks/{id} returns the same data.
    if task_id is not None:
        fetched_task = _get_task_by_id(task_id)
        assert isinstance(fetched_task, dict), f"GET /tasks/{task_id} should return a JSON object"
        assert fetched_task.get("title") == unique_title, "Fetched task title does not match the created one"
        assert fetched_task.get("description") == task_payload["description"], "Fetched task description mismatch"
    else:
        # Uncertainty comment: the service may not expose a task identifier in the creation response.
        # In that case, we rely solely on the presence of the task in the list endpoint.
        pass

    # Cleanup note: In a real test suite we might delete the created task to keep the environment clean,
    # but the OpenAPI spec does not document a DELETE operation, so we omit it here.
