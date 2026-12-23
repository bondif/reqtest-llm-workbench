import uuid
import pytest
import requests

BASE_URL = "http://testserver"

def test_tasks_are_empty_after_deletion():
    """
    Test that GET /tasks/ returns an empty list after all created tasks have been deleted.
    """
    created_task_ids = []

    # Create two unique tasks
    for _ in range(2):
        task_payload = {
            "title": f"test-task-{uuid.uuid4()}",
            "description": None,
            "completed": False
        }
        create_resp = requests.post(
            f"{BASE_URL}/tasks/",
            json=task_payload,
            timeout=20
        )
        # Assert that the task was created successfully (201 Created)
        assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
        task_data = create_resp.json()
        # The response should contain an 'id' field as per the Task schema
        assert "id" in task_data, "Response JSON does not contain 'id'"
        created_task_ids.append(task_data["id"])

    # Delete each created task
    for task_id in created_task_ids:
        delete_resp = requests.delete(
            f"{BASE_URL}/tasks/{task_id}",
            timeout=20
        )
        # Assert that the deletion was successful (204 No Content)
        assert delete_resp.status_code == 204, f"Expected 204 No Content, got {delete_resp.status_code}"

    # Retrieve all tasks after deletion
    get_resp = requests.get(
        f"{BASE_URL}/tasks/",
        timeout=20
    )
    # Assert that the GET request succeeded (200 OK)
    assert get_resp.status_code == 200, f"Expected 200 OK, got {get_resp.status_code}"
    tasks_list = get_resp.json()
    # Assert that the response is a list
    assert isinstance(tasks_list, list), f"Expected response to be a list, got {type(tasks_list)}"
    # Assert that the list is empty, fulfilling the requirement
    assert tasks_list == [], f"Expected empty list after deletion, got {tasks_list}"
