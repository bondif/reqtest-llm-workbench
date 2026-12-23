import uuid
import requests
import pytest

BASE_URL = "http://testserver"

def test_put_body_id_ignored():
    """
    Test that the system ignores any 'id' field in the PUT body and only mutates
    the task addressed by the URL.
    """
    # Create a unique task
    unique_title = f"test-task-{uuid.uuid4()}"
    create_payload = {
        "title": unique_title,
        "description": "initial description",
        "completed": False
    }
    create_resp = requests.post(
        f"{BASE_URL}/tasks/",
        json=create_payload,
        timeout=20
    )
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
    task = create_resp.json()
    task_id = task["id"]

    # Prepare a PUT payload that includes an 'id' field that differs from the URL id
    # Note: The OpenAPI spec does not define an 'id' field in the request body,
    # but the requirement specifies that the system should ignore it.
    put_payload = {
        "id": 9999,  # arbitrary id that should be ignored
        "title": f"{unique_title}-updated",
        "description": "updated description",
        "completed": True
    }
    put_resp = requests.put(
        f"{BASE_URL}/tasks/{task_id}",
        json=put_payload,
        timeout=20
    )
    assert put_resp.status_code == 200, f"Expected 200 OK, got {put_resp.status_code}"

    # Retrieve the task to verify that the id was not changed and the fields were updated
    get_resp = requests.get(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20
    )
    assert get_resp.status_code == 200, f"Expected 200 OK on GET, got {get_resp.status_code}"
    updated_task = get_resp.json()

    # Assert that the task id remains unchanged
    assert updated_task["id"] == task_id, "Task ID was altered by PUT request"
    # Assert that the 'id' field in the PUT body was ignored (i.e., not reflected in the response)
    assert updated_task["id"] != 9999, "PUT body 'id' field was not ignored"

    # Assert that the updated fields are present and correct
    assert updated_task["title"] == f"{unique_title}-updated", "Title was not updated correctly"
    assert updated_task["description"] == "updated description", "Description was not updated correctly"
    assert updated_task["completed"] is True, "Completed flag was not updated correctly"

    # Clean up: delete the task
    delete_resp = requests.delete(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=20
    )
    assert delete_resp.status_code == 204, f"Expected 204 No Content on DELETE, got {delete_resp.status_code}"
