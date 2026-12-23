import uuid
import pytest
import requests

BASE_URL = "http://testserver"
TIMEOUT = 20  # seconds


def test_unsupported_method_on_task_returns_405():
    """
    The system shall respond with HTTP 405 when using an unsupported method against /tasks/{task_id}.
    """
    # Create a new task to obtain a valid task_id
    create_payload = {
        "title": f"test task {uuid.uuid4()}",
        "description": "A task created for testing unsupported method handling.",
        "completed": False,
    }
    create_resp = requests.post(
        f"{BASE_URL}/tasks/",
        json=create_payload,
        timeout=TIMEOUT,
    )
    assert create_resp.status_code == 201, f"Task creation failed: {create_resp.status_code} {create_resp.text}"
    task_data = create_resp.json()
    assert isinstance(task_data, dict), "Task creation response is not a JSON object."
    assert "id" in task_data, "Task creation response missing 'id' field."
    task_id = task_data["id"]
    assert isinstance(task_id, int), f"Task ID is not an integer: {task_id}"

    # Attempt to use an unsupported method (POST) on /tasks/{task_id}
    unsupported_resp = requests.post(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=TIMEOUT,
    )
    assert unsupported_resp.status_code == 405, (
        f"Expected 405 for unsupported method on /tasks/{{task_id}}, "
        f"got {unsupported_resp.status_code} instead. Response body: {unsupported_resp.text}"
    )
    # Optional: verify that the Allow header includes the supported methods
    allow_header = unsupported_resp.headers.get("Allow", "")
    assert "GET" in allow_header and "PUT" in allow_header and "DELETE" in allow_header, (
        f"Allow header missing expected methods: {allow_header}"
    )
