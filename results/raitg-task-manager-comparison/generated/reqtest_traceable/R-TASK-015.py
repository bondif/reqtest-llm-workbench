import uuid
import pytest
import requests

BASE_URL = "http://testserver"
TIMEOUT = 20  # seconds


def create_task(title: str, description: str | None = None, completed: bool = False):
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    if completed:
        payload["completed"] = completed
    response = requests.post(
        f"{BASE_URL}/tasks/",
        json=payload,
        timeout=TIMEOUT,
    )
    assert response.status_code == 201, f"Expected 201 Created, got {response.status_code}"
    return response.json()


def update_task(task_id: int, payload: dict):
    response = requests.put(
        f"{BASE_URL}/tasks/{task_id}",
        json=payload,
        timeout=TIMEOUT,
    )
    assert response.status_code == 200, f"Expected 200 OK, got {response.status_code}"
    return response.json()


def test_completed_true_sets_true():
    # Create a new task with default completed=False
    unique_title = f"Test Task {uuid.uuid4()}"
    created_task = create_task(title=unique_title)
    task_id = created_task["id"]

    # Verify that the task was created with completed=False
    assert created_task["completed"] is False, (
        f"Task should be created with completed=False, got {created_task['completed']}"
    )
    assert created_task["title"] == unique_title, (
        f"Task title mismatch: expected {unique_title}, got {created_task['title']}"
    )

    # Update the task to set completed=True
    updated_task = update_task(task_id, {"completed": True})

    # Assert that the update succeeded and completed is now True
    assert updated_task["completed"] is True, (
        f"After update, completed should be True, got {updated_task['completed']}"
    )
    # The task ID should remain unchanged
    assert updated_task["id"] == task_id, (
        f"Task ID should remain {task_id}, got {updated_task['id']}"
    )
    # The title should remain unchanged when not updated
    assert updated_task["title"] == unique_title, (
        f"Task title should remain {unique_title}, got {updated_task['title']}"
    )

    # Update the
