import uuid

import pytest
import requests

BASE_URL = "http://testserver"


def test_post_task_trims_title():
    """
    The system shall trim leading and trailing whitespace from the title on POST /tasks/.
    """
    # Unique title containing leading and trailing whitespace
    raw_title = f"   {uuid.uuid4()}   "
    payload = {"title": raw_title, "description": "Test task", "completed": False}

    # POST the task
    resp = requests.post(f"{BASE_URL}/tasks/", json=payload, timeout=20)
    assert resp.status_code == 201, f"Expected 201 Created, got {resp.status_code}"
    data = resp.json()

    # The response must contain a title field
    assert "title" in data, "Response missing title field"

    # The title returned by the service should be trimmed
    trimmed_title = data["title"]
    expected_title = raw_title.strip()
    assert (
        trimmed_title == expected_title
    ), f"Title not trimmed: expected '{expected_title}', got '{trimmed_title}'"

    # Verify that the stored task can be retrieved with the trimmed title
    task_id = data.get("id")
    assert task_id is not None, "Response missing id"

    get_resp = requests.get(f"{BASE_URL}/tasks/{task_id}", timeout=20)
    assert get_resp.status_code == 200, f"GET task failed with status {get_resp.status_code}"
    get_data = get_resp.json()
    assert (
        get_data["title"] == expected_title
    ), "GET returned untrimmed title"
