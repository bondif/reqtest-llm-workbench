import uuid
import pytest
import requests

BASE_URL = "http://testserver"

def test_tasks_table_created():
    """
    Test that the tasks table is created and usable at application startup.
    This is verified by successfully creating a task and retrieving it.
    """
    # Unique title to avoid collisions
    unique_title = f"test-task-{uuid.uuid4()}"
    payload = {"title": unique_title}

    # Create a new task
    create_resp = requests.post(
        f"{BASE_URL}/tasks/",
        json=payload,
        timeout=20,
    )
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
    create_data = create_resp.json()
    # Assert required fields are present
    assert "id" in create_data, "Response missing 'id'"
    assert "title" in create_data, "Response missing 'title'"
    assert "created_at" in create_data, "Response missing 'created_at'"
    # Validate field types
    assert isinstance(create_data["id"], int), "'id' should be an integer"
    assert create_data["title"] == unique_title, "Returned title does not match"
    assert isinstance(create_data["created_at"], str), "'created_at' should be a string"

    created_id = create_data["id"]

    # Retrieve all tasks and verify the created task is present
    list_resp = requests.get(
        f"{BASE_URL}/tasks/",
        timeout=20,
    )
    assert list_resp.status_code == 200, f"Expected 200 OK, got {list_resp.status_code}"
    tasks = list_resp.json()
    assert isinstance(tasks, list), "Response should be a list of tasks"
    # Find the task by id
    matching_tasks = [t for t in tasks if t.get("id") == created_id]
    assert matching_tasks, f"Created task with id {created_id} not found in task list"
    # Verify the found task's title matches
    assert matching_tasks[0]["title"] == unique_title, "Task title mismatch in list response"
    # Optional: ensure created_at is present in the list response
    assert "created_at" in matching_tasks[0], "Task missing 'created_at' in list response"
