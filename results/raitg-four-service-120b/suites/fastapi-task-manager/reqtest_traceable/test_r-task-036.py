import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _post_task(title: str, completed: bool):
    """
    Create a new task.

    The OpenAPI spec does not document the exact endpoint or payload,
    but the natural‑language requirement implies a typical REST pattern.
    If the service does not implement this endpoint the test will fail,
    indicating a defect with respect to the requirement.
    """
    url = f"{BASE_URL}/tasks"
    payload = {"title": title, "completed": completed}
    response = requests.post(url, json=payload, timeout=TIMEOUT)
    # Accept any documented 2xx success code; none are documented, so we accept any 2xx.
    assert 200 <= response.status_code < 300, f"POST /tasks returned unexpected status {response.status_code}"
    data = response.json()
    # Expect the created task representation to contain an identifier.
    assert "id" in data, "Created task response missing 'id'"
    return data["id"]


def _get_tasks(completed: bool = None):
    """
    Retrieve tasks, optionally filtered by completed status.

    The query parameter name is inferred as 'completed' per the requirement.
    """
    url = f"{BASE_URL}/tasks"
    params = {}
    if completed is not None:
        # The API likely expects a boolean string; using lower‑case Python bool conversion.
        params["completed"] = str(completed).lower()
    response = requests.get(url, params=params, timeout=TIMEOUT)
    assert 200 <= response.status_code < 300, f"GET /tasks returned unexpected status {response.status_code}"
    return response.json()


@pytest.fixture(scope="function")
def created_tasks():
    """
    Create a pair of tasks: one completed and one not.
    Cleanup is not performed because the OpenAPI spec does not define a DELETE operation.
    """
    task_ids = {}
    # Use UUIDs to avoid collisions with existing data.
    title_completed = f"test-task-completed-{uuid.uuid4()}"
    title_incomplete = f"test-task-incomplete-{uuid.uuid4()}"

    task_ids["completed"] = _post_task(title_completed, True)
    task_ids["incomplete"] = _post_task(title_incomplete, False)

    yield task_ids
    # Note: Cleanup (e.g., DELETE) is omitted due to lack of documented endpoint.


def test_filter_tasks_by_completed_status(created_tasks):
    """
    Verify that supplying the 'completed' query parameter filters tasks accordingly.
    """
    # Retrieve only completed tasks.
    completed_tasks = _get_tasks(completed=True)
    # All returned tasks must have completed == True.
    for task in completed_tasks:
        assert task.get("completed") is True, "Task returned in completed filter does not have completed=True"

    # The task we created as completed must be present.
    completed_ids = {task.get("id") for task in completed_tasks}
    assert created_tasks["completed"] in completed_ids, "Created completed task not found in filtered results"

    # Retrieve only incomplete (not completed) tasks.
    incomplete_tasks = _get_tasks(completed=False)
    for task in incomplete_tasks:
        assert task.get("completed") is False, "Task returned in incomplete filter does not have completed=False"

    incomplete_ids = {task.get("id") for task in incomplete_tasks}
    assert created_tasks["incomplete"] in incomplete_ids, "Created incomplete task not found in filtered results"

    # Ensure that the opposite task does not appear in each filtered list.
    assert created_tasks["incomplete"] not in completed_ids, "Incomplete task incorrectly appears in completed filter"
    assert created_tasks["completed"] not in incomplete_ids, "Completed task incorrectly appears in incomplete filter"
