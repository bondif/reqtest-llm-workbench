import uuid
import requests
import pytest

BASE_URL = "http://testserver"
TIMEOUT = 20  # seconds

def create_task(title: str, completed: bool):
    """Create a task via POST /tasks/ and return the JSON response."""
    payload = {"title": title, "completed": completed}
    response = requests.post(
        f"{BASE_URL}/tasks/",
        json=payload,
        timeout=TIMEOUT,
    )
    assert response.status_code == 201, f"Expected 201 Created, got {response.status_code}"
    data = response.json()
    # The spec requires title, id, created_at in the response
    assert "title" in data and data["title"] == title
    assert "id" in data
    assert "created_at" in data
    return data

def get_tasks(completed: str = None):
    """Retrieve tasks via GET /tasks/ with optional completed filter."""
    params = {}
    if completed is not None:
        params["completed"] = completed
    response = requests.get(
        f"{BASE_URL}/tasks/",
        params=params,
        timeout=TIMEOUT,
    )
    assert response.status_code == 200, f"Expected 200 OK, got {response.status_code}"
    return response.json()

@pytest.mark.timeout(TIMEOUT)
def test_task_filter_by_completed_status():
    """
    Test that the system optionally filters tasks by completed status
    when the 'completed' query parameter is supplied.
    """
    # Create two tasks with distinct completed statuses
    title_true = f"task-{uuid.uuid4()}"
    title_false = f"task-{uuid.uuid4()}"
    task_true = create_task(title_true, completed=True)
    task_false = create_task(title_false, completed=False)

    # Retrieve all tasks without filter
    all_tasks = get_tasks()
    # All created tasks should be present
    all_ids = {t["id"] for t in all_tasks}
    assert task_true["id"] in all_ids, "Completed=True task missing from unfiltered list"
    assert task_false["id"] in all_ids, "Completed=False task missing from unfiltered list"

    # Retrieve tasks filtered by completed=true
    true_tasks = get_tasks(completed="true")
    # Only the completed=True task should appear
    true_ids = {t["id"] for t in true_tasks}
    assert task_true["id"] in true_ids, "Completed=True task missing from filtered list"
    assert task_false["id"] not in true_ids, "Completed=False task incorrectly returned in filtered list"
    # All returned tasks must have completed=True
    for t in true_tasks:
        assert t.get("completed") is True, f"Task {t['id']} returned with completed={t.get('completed')}"

    # Retrieve tasks filtered by completed=false
    false_tasks = get_tasks(completed="false")
    # Only the completed=False task should appear
    false_ids = {t["id"] for t in false_tasks}
    assert task_false["id"] in false_ids, "Completed=False task missing from filtered list"
    assert task_true["id"] not in false_ids, "Completed=True task incorrectly returned in filtered list"
    # All returned tasks must have completed=False
    for t in false_tasks:
        assert t.get("completed") is False, f"Task {t['id']} returned with completed={t.get('completed')}"
"""
Note: The OpenAPI spec marks the 'completed' query parameter type as unspecified.
The test assumes the service accepts the string values "true" and "false" for filtering.
If the service expects boolean values, adjust the query parameter accordingly.
"""
