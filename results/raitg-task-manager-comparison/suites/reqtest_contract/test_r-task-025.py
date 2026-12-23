import uuid
import requests
import pytest

BASE_URL = "http://testserver"

def test_tasks_content_type_json():
    """
    Verify that all /tasks endpoints that return a body respond with
    Content-Type: application/json.
    """
    # Create a unique task title
    unique_title = f"test-task-{uuid.uuid4()}"
    create_payload = {"title": unique_title}

    # POST /tasks/ - create a new task
    create_resp = requests.post(
        f"{BASE_URL}/tasks/",
        json=create_payload,
        timeout=20,
    )
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
    content_type = create_resp.headers.get("Content-Type", "")
    assert "application/json" in content_type, f"Expected application/json Content-Type, got {content_type}"
    created_task = create_resp.json()
    assert isinstance(created_task, dict), "Response body should be a JSON object"
    task_id = created_task.get("id")
    assert isinstance(task_id, int), "Task ID should be an integer"

    # GET /tasks/ - retrieve all tasks
    list_resp = requests.get(
        f"{BASE_URL}/tasks/",
        timeout=20,
    )
    assert list_resp.status_code == 200, f"Expected 200 OK, got {list_resp.status_code}"
    content_type = list_resp.headers.get("Content-Type", "")
    assert "application/json" in content_type, f"Expected application/json Content-Type, got {content_type}"
    tasks_list = list_resp.json()
    assert isinstance(tasks_list, list), "Response body should be a JSON array"

    # GET /tasks/{task_id} - retrieve the created task
    get_resp = requests.get(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20,
    )
    assert get_resp.status_code == 200, f"Expected 200 OK, got {get_resp.status_code}"
    content_type = get_resp.headers.get("Content-Type", "")
    assert "application/json" in content_type, f"Expected application/json Content-Type, got {content_type}"
    task = get_resp.json()
    assert isinstance(task, dict), "Response body should be a JSON object"

    # PUT /tasks/{task_id} - update the task
    update_payload = {"title": f"{unique_title}-updated"}
    update_resp = requests.put(
        f"{BASE_URL}/tasks/{task_id}",
        json=update_payload,
        timeout=20,
    )
    assert update_resp.status_code == 200, f"Expected 200 OK, got {update_resp.status_code}"
    content_type = update_resp.headers.get("Content-Type", "")
    assert "application/json" in content_type, f"Expected application/json Content-Type, got {content_type}"
    updated_task = update_resp.json()
    assert isinstance(updated_task, dict), "Response body should be a JSON object"
    assert updated_task.get("title") == update_payload["title"], "Title should be updated"
"""
This test covers the requirement that all /tasks endpoints returning a body
must use the application/json Content-Type. It performs a full CRUD cycle
on a task, asserting the Content-Type header and that the response body is
valid JSON for each relevant operation. The test will fail if any of the
endpoints return a different Content-Type or a non-JSON body.
"""
