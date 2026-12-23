import uuid

import pytest
import requests

BASE_URL = "http://testserver"


def test_utf8_task_title():
    """
    Test that the system accepts task titles containing UTF-8 characters
    and returns them intact.
    """
    # Unique UTF-8 title containing non‑ASCII characters and an emoji
    title = f"测试任务 {uuid.uuid4()} 🚀"

    # Create a new task
    create_payload = {"title": title}
    create_resp = requests.post(
        f"{BASE_URL}/tasks/",
        json=create_payload,
        timeout=20,
    )
    assert create_resp.status_code == 201, f"Unexpected status code: {create_resp.status_code}"
    create_data = create_resp.json()
    # The response must contain the title we sent
    assert create_data.get("title") == title, "Returned title does not match the one sent"
    # The response must contain an integer id
    task_id = create_data.get("id")
    assert isinstance(task_id, int), f"Task ID is not an integer: {task_id}"
    # The response must contain a created_at timestamp
    assert "created_at" in create_data, "Missing created_at in response"

    try:
        # Retrieve the task we just created
        get_resp = requests.get(
            f"{BASE_URL}/tasks/{task_id}",
            timeout=20,
        )
        assert get_resp.status_code == 200, f"Unexpected status code on GET: {get_resp.status_code}"
        get_data = get_resp.json()
        # The retrieved title must match the original UTF‑8 title
        assert get_data.get("title") == title, "Retrieved title does not match the one sent"
    finally:
        # Clean up: delete the task we created
        delete_resp = requests.delete(
            f"{BASE_URL}/tasks/{task_id}",
            timeout=20,
        )
        assert delete_resp.status_code == 204, f"Unexpected status code on DELETE: {delete_resp.status_code}"
