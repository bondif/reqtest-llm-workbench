import uuid

import pytest
import requests

BASE_URL = "http://testserver"


@pytest.fixture
def base_url() -> str:
    return BASE_URL


def test_utf8_task_title(base_url: str) -> None:
    """
    The system shall accept task titles containing UTF-8 characters and return them intact.
    """
    # Unique UTF-8 title
    title = f"测试任务-{uuid.uuid4()}"
    payload = {"title": title}

    # Create task
    create_resp = requests.post(
        f"{base_url}/tasks/", json=payload, timeout=20
    )
    assert create_resp.status_code == 201, (
        f"Expected 201 Created, got {create_resp.status_code}"
    )
    task = create_resp.json()
    assert "id" in task, "Response missing task id"
    task_id = task["id"]

    # Retrieve task
    get_resp = requests.get(f"{base_url}/tasks/{task_id}", timeout=20)
    assert get_resp.status_code == 200, (
        f"Expected 200 OK, got {get_resp.status_code}"
    )
    retrieved_task = get_resp.json()
    assert retrieved_task.get("title") == title, (
        f"Title mismatch: expected {title!r}, got {retrieved_task.get('title')!r}"
    )

    # Verify task appears in list
    list_resp = requests.get(f"{base_url}/tasks/", timeout=20)
    assert list_resp.status_code == 200, (
        f"Expected 200 OK for list, got {list_resp.status_code}"
    )
    tasks = list_resp.json()
    found = any(t.get("id") == task_id and t.get("title") == title for t in tasks)
    assert found, "Created task not found in list"
