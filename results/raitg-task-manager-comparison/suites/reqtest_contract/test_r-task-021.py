import uuid

import pytest
import requests

BASE_URL = "http://testserver"


def test_task_persistence_across_requests():
    """
    Verify that a newly created task is persisted and retrievable across separate GET requests.
    """
    # Create a unique task title to avoid collisions with existing data.
    unique_title = f"test-task-{uuid.uuid4()}"
    # The OpenAPI spec defines 'description' as nullable; we explicitly send null.
    payload = {"title": unique_title, "description": None, "completed": False}

    # POST /tasks/ to create a new task.
    resp = requests.post(f"{BASE_URL}/tasks/", json=payload, timeout=20)
    assert resp.status_code == 201, f"POST /tasks/ returned {resp.status_code}"
    created = resp.json()
    # Assert required fields are present and correctly typed.
    assert "id" in created and isinstance(created["id"], int)
    assert created["title"] == unique_title
    assert created["description"] is None
    assert created["completed"] is False
    task_id = created["id"]

    # First GET /tasks/{task_id} to retrieve the newly created task.
    resp_get = requests.get(f"{BASE_URL}/tasks/{task_id}", timeout=20)
    assert resp_get.status_code == 200, f"GET /tasks/{task_id} returned {resp_get.status_code}"
    retrieved = resp_get.json()
    assert retrieved["id"] == task_id
    assert retrieved["title"] == unique_title
    assert retrieved["description"] is None
    assert retrieved["completed"] is False

    # GET /tasks/ to list all tasks and confirm the new task is present.
    resp_all = requests.get(f"{BASE_URL}/tasks/", timeout=20)
    assert resp_all.status_code == 200, f"GET /tasks/ returned {resp_all.status_code}"
    tasks = resp_all.json()
    assert isinstance(tasks, list), "GET /tasks/ did not return a list"
    # Verify that the created task appears in the list.
    assert any(t.get("id") == task_id for t in tasks), f"Task id {task_id} not found in task list"

    # Second GET /tasks/{task_id} to confirm persistence across requests.
    resp_get2 = requests.get(f"{BASE_URL}/tasks/{task_id}", timeout=20)
    assert resp_get2.status_code == 200, f"Second GET /tasks/{task_id} returned {resp_get2.status_code}"
    retrieved2 = resp_get2.json()
    # The data should match the first retrieval.
    assert retrieved2 == retrieved, "Data mismatch on subsequent GET request"
