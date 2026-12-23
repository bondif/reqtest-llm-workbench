import uuid
import pytest
import requests

BASE_URL = "http://testserver"
TIMEOUT = 20  # seconds


def create_task(title: str, description: str | None = None, completed: bool = False) -> dict:
    """Create a new task and return the parsed JSON response."""
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    payload["completed"] = completed
    resp = requests.post(
        f"{BASE_URL}/tasks/",
        json=payload,
        timeout=TIMEOUT,
    )
    assert resp.status_code == 201, f"Expected 201 Created, got {resp.status_code}"
    return resp.json()


def get_task(task_id: int) -> dict:
    """Retrieve a task by ID."""
    resp = requests.get(
        f"{BASE_URL}/tasks/{task_id}",
        timeout=TIMEOUT,
    )
    assert resp.status_code == 200, f"Expected 200 OK, got {resp.status_code}"
    return resp.json()


def update_task(task_id: int, body: dict) -> dict:
    """Update a task by ID with the given body."""
    resp = requests.put(
        f"{BASE_URL}/tasks/{task_id}",
        json=body,
        timeout=TIMEOUT,
    )
    assert resp.status_code == 200, f"Expected 200 OK, got {resp.status_code}"
    return resp.json()


@pytest.fixture
def new_task():
    """Create a task and provide its ID for tests."""
    title = f"test-task-{uuid.uuid4()}"
    task = create_task(title=title)
    return task


def test_ignore_id_in_put_body(new_task):
    """
    The system shall ignore any id field in the PUT body and only mutate the task addressed by the URL.
    """
    original_id = new_task["id"]
    original_title = new_task["title"]

    # Prepare an update payload that includes an id field different from the URL's task_id
    update_payload = {
        "id": 999999,  # arbitrary id that should be ignored
        "title": f"updated-{uuid.uuid4()}",
        "description": "Updated description",
        "completed": True,
    }

    # Perform the PUT request
    updated_task = update_task(original_id, update_payload)

    # Assert that the response status code is 200 (successful update)
    assert updated_task["id"] == original_id, (
        f"Task ID was changed from {original_id} to {updated_task['id']} "
        "when it should have been ignored."
    )

    # Assert that the title was updated as per the payload
    assert updated_task["title"] == update_payload["title"], (
        f"Task title was not updated. Expected '{update_payload['title']}', "
        f"got '{updated_task['title']}'."
    )

    # Assert that the description was updated
    assert updated_task["description"] == update_payload["description"], (
        f"Task description was not updated. Expected '{update_payload['description']}', "
        f"got '{updated_task['description']}'."
    )

    # Assert that the completed flag was updated
    assert updated_task["completed"] is True, (
        f"Task completed flag was not updated. Expected True, got {updated_task['completed']}."
    )

    # Retrieve the task again to ensure persistence of changes
    persisted_task = get_task(original_id)
    assert persisted_task["title"] == update_payload["title"], (
        f"Persisted task title mismatch. Expected '{update_payload['title']}', "
        f"got '{persisted_task['title']}'."
    )
    assert persisted_task["description"] == update_payload["description"], (
        f"Persisted task description mismatch. Expected '{update_payload['description']}', "
        f"got '{persisted_task['description']}'."
    )
    assert persisted_task["completed"] is True, (
        f"Persisted task completed flag mismatch. Expected True, got {persisted_task['completed']}."
    )

    # The updated_at field may or may not be present; if present, it should be a string.
    # We do not assert its value because the specification does not guarantee its format.
    if "updated_at" in persisted_task:
        assert isinstance(persisted_task["updated_at"], str), (
            f"updated_at field should be a string, got {type(persisted_task['updated_at'])}."
        )
    # Note: We do not assert that the 'created_at' field remains unchanged because the
    # specification does not explicitly state that it must be preserved, but it is
    # generally expected. If the implementation changes this behavior, the test
    # will still pass as long as the id is not altered.
